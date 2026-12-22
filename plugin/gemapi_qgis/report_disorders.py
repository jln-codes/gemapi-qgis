"""Fiches et registre de suivi composés avec le moteur PDF de QGIS."""

from contextlib import nullcontext
from pathlib import Path
from tempfile import TemporaryDirectory

from qgis.PyQt.QtGui import QColor
from qgis.core import (
    Qgis, QgsAbstractLayoutIterator, QgsGeometry, QgsLayoutExporter, QgsRectangle,
)

from .date_display import display_date as _date
from .perf import ENABLED, measure
from .report_data import business_label
from .report_maps import (IgnNetworkProbe, background, location_layers, dimensional_sources,
                          overlay_layer, layer_order, record_srid, fit_extent, rasterize_report_maps)
from .report_pdf import (_attachment_lines, _label, configure_report_font,
                         BLUE, DARK_BLUE, GRAY, PALE, TABLE_HEADER_TEXT)
from .surveillance_report_data import GROUPS, group_compatibility
from .report_composition import Pages, photo_entries, available_count, photos, map_block, album_requirements

WIDTH, HEIGHT, LEFT, CONTENT, BOTTOM = 210, 297, 10, 190, 282
TABLE = (
    ("Désordre et patrimoine", 59), ("Type", 33),
    ("Date de dernière\nobservation et urgence", 42), ("Observation et suite", 56),
)



def _lines(value, width=CONTENT, size=9, *, bold=False):
    return [line for p in str(value).splitlines()
            for line in (_attachment_lines(p, width - 4, size, bold=bold) or [""])]


def _items(*pairs):
    return "  ·  ".join(f"{key} : {value}" for key, value in pairs if value is not None and value != "")


def _path(row):
    return " › ".join(p["designation"] for p in reversed(row["parents"]))


def _group_values(row, key):
    if key == "communes":
        return row["communes"]
    fields = {"categories": ("category_id", "category"), "types": ("type_id", "type"),
              "urgences": ("urgency_id", "urgency"), "states": ("state_id", "state")}
    if key in fields:
        identity, label = fields[key]
        return [(row[identity], row[label])] if row[identity] else ()
    result = []
    for index, parent in enumerate(row["parents"]):
        if parent["famille"] != key:
            continue
        label = parent["designation"]
        if business_label(label) != label and index + 1 < len(row["parents"]):
            label = business_label(label) + " · " + business_label(row["parents"][index + 1]["designation"])
        result.append((parent["objet_id"], label))
    return result


def grouped(records, groups, depth=0):
    """Les totaux d'un niveau portent chacun sur des UUID distincts."""
    if not groups:
        return
    key, *remaining = groups
    missing = ("Non renseigné" if key in ("types", "categories") else
               "Hors des communes enregistrées" if key == "communes" else "Sans rattachement")
    buckets = {}
    for row in records:
        for identity, label in _group_values(row, key) or [(None, missing)]:
            bucket = buckets.setdefault(identity, (label, {}))
            bucket[1][row["id"]] = row
    for label, rows in sorted(buckets.values(), key=lambda bucket: (bucket[0] or "").casefold()):
        members = list(rows.values())
        yield depth, f"{GROUPS[key]} · {label or 'Non renseigné'}", len(members), None if remaining else members
        yield from grouped(members, remaining, depth + 1)


def _sources(row):
    result = []
    if row.get("own_wkt"):
        result.append((row["own_wkt"],"propre","Désordres","desordres"))
    if row.get("parent_wkt") and row["parents"]:
        result.append((row["parent_wkt"],"reference","Patrimoine de rattachement",
                       row["parents"][0]["famille"]))
    return result


def group_disorder_layers(rows):
    grouped_shapes = {}
    seen = set()
    extent = None
    srid = record_srid(rows[0])
    for row in rows:
        for wkt,kind,label,family in dimensional_sources(_sources(row)):
            geometry=QgsGeometry.fromWkt(wkt)
            if geometry.isEmpty():
                continue
            if kind=="propre":
                if extent is None:
                    extent=QgsRectangle(geometry.boundingBox())
                else:
                    extent.combineExtentWith(geometry.boundingBox())
            key=(wkt,kind,family)
            if kind=="reference" and key in seen:
                continue
            seen.add(key)
            grouped_shapes.setdefault((geometry.wkbType(),family,kind=="propre"),[]).append(geometry)
    if extent is None:
        return [],None
    layers=[overlay_layer(shapes,family,own,srid,"Désordres" if own else "Patrimoine de rattachement")
            for (_,family,own),shapes in grouped_shapes.items()]
    layers.sort(key=layer_order)
    extent.grow(75)
    return layers,fit_extent(extent,CONTENT/79)


def _observation(pages,row,entries=None,row_limit=None):
    heading = _date(row["date_observation"]) + "  ·  " + (row["urgency"] or "Indéfini")
    subject = pages.subject
    pages.subject = _date(row["date_observation"]) + " · " + (subject or "")
    pages.need(14)
    pages.text(heading,color=BLUE,bold=True)
    pages.text(row["designation"])
    if row["commentaire"]:
        pages.text(row["commentaire"])
    if row["action"]:
        pages.text("Suite à apporter : "+row["action"],color=GRAY)
    if entries:
        photos(pages,entries,row_limit=row_limit)
    pages.y+=3
    pages.subject = subject


def _sheet(row,first_number,basemap,kind,scratch,editor_name=None):
    pages=Pages("Fiche de désordre",first_number=first_number,editor=editor_name)
    pages.new(subject=row["designation"])
    pages.card(row["designation"],[
        ("Type",row["type"],"État",row["state"]),
        ("Catégorie",row["category"],"Urgence",row["urgency"]),
        ("Suivi"," → ".join(filter(None,(_date(row["date_debut"]),_date(row["date_fin"])))),
         "Commune(s)",", ".join(label for _,label in row["communes"]))],
        [("Rattachement",_path(row) or row["parent"]),
         ("Localisation",_items(("Côté",row["cote"] if row["cote"]!="Indéfini" else ""),
                                  ("Position",row["position"] if row["position"]!="Indéfini" else ""))),
         ("Commentaire",row["commentaire"])])
    observations=row["observations"]
    date_counts = {}
    for observation in observations:
        day = observation["date_observation"]
        date_counts[day] = date_counts.get(day, 0) + 1
    entries = [photo_entries(o["photos"], scratch, o["date_observation"],
                             o["designation"] if date_counts[o["date_observation"]] > 1 else None)
               for o in observations]
    count=sum(available_count(e) for e in entries)
    text_size=sum(len(str(o.get("commentaire") or ""))+len(str(o.get("designation") or "")) for o in observations)
    short=len(observations)<=3 and text_size<650 and count<=4
    if short:
        pages.section("Historique des observations", keep=14)
        if not observations:
            pages.text("Ce désordre n’a encore fait l’objet d’aucune observation.")
        for o in observations:
            _observation(pages,o)
    height=(min(135,max(53,pages.remaining-27-(len(observations)*14 if not short else 0)))
            if count==0 else 53 if count<=2 else 40)
    layers,extent=location_layers(row,CONTENT/height,sources=_sources(row),frame_own_geometry=True)[:2]
    map_block(pages,[row],layers,extent,basemap,kind,height,disorder=True)
    if short:
        visits = sorted(zip(observations, entries), key=lambda pair: (pair[0]["date_observation"], pair[0]["id"]))
        photos(pages, [entry for _, album in visits for entry in album], heading="Suivi photographique")
    else:
        # Mesurer les blocs consécutifs qui peuvent partager une page ; partager
        # l'espace restant entre les rangées, sans un nombre fixe par page.
        def requirements(observation, album):
            fields = [
                _date(observation["date_observation"]) + " · " + (observation["urgency"] or "Indéfini"),
                observation.get("designation"), observation.get("commentaire"),
                "Suite à apporter : " + observation["action"] if observation.get("action") else "",
            ]
            height = 4.5 * sum(len(_attachment_lines(field, CONTENT, 9))
                               for field in fields if field) + 3
            album_height, rows = album_requirements(album)
            return height + album_height, rows

        pending = list(zip(observations, entries))
        # Un titre d'historique reste avec le début de la première visite.
        # Si la visite dépasse une page, réserver une page presque entière
        # pour commencer son texte et ses photographies.
        first_height, _ = requirements(*pending[0])
        pages.section("Historique des observations", keep=max(14, min(220, first_height)))
        while pending:
            total=rows=count=0
            for o,album in pending:
                required,nrows=requirements(o,album)
                if total+required>pages.remaining:
                    break
                total+=required;rows+=nrows;count+=1
            if count==0:
                if pages.remaining<220:
                    pages.new(continued=True)
                    continue
                count=1
            row_limit=40+max(0,pages.remaining-total)/max(1,rows) if rows else None
            for _ in range(count):
                o,album=pending.pop(0)
                _observation(pages,o,album,row_limit)
            if pending:
                pages.new(continued=True)
    return pages


def terminal_groups(records,groups):
    if not groups:
        return [((),records)]
    result=[]
    path=[]
    for depth,title,count,rows in grouped(records,groups):
        path=path[:depth]+[(title,count)]
        if rows is not None:
            result.append((tuple(path),rows))
    return result


class _RegistryPages(Pages):
    def __init__(self, editor_name=None):
        super().__init__("Rapport synthétique des désordres", editor=editor_name)
        self.table=False
        self.maps = []
        self.new()

    def new(self,**kwargs):
        super().new(**kwargs)
        if self.table:
            self.headings()

    def headings(self):
        x=LEFT
        for title,width in TABLE:
            _label(self.layout,title,x+1,self.base+self.y,width-1,11,8,TABLE_HEADER_TEXT,True,PALE)
            x+=width
        self.y+=12

    def row(self,record,alternate,groups,path):
        identity=[record["designation"],record["parent"]+(" · "+record["state"] if "states" not in groups else "")]
        communes=[label for _,label in record["communes"]]
        if not ("communes" in groups and len(communes)==1):
            identity.append(", ".join(communes))
        values=("\n".join(filter(None,identity)),
                "\n".join(filter(None,(record["type"],record["category"] if "categories" not in groups and (not record["type"] or record["type"]=="Indéfini") else ""))),
                ((_date(record["latest_date"])+"\n"+record["urgency"]) if record["latest_date"] else "Jamais observé"),
                "\n".join(filter(None,(record.get("latest_designation"),record.get("latest_commentaire"),("Suite : "+record["latest_action"]) if record.get("latest_action") else ""))))
        cells=[_lines(value,width,8) for value,(_,width) in zip(values,TABLE)]
        height=3.8*max(map(len,cells))+2
        if height<=220:
            self.need(height)
        for i in range(max(map(len,cells))):
            previous_page = self.pages
            self.need(3.8)
            if i and previous_page != self.pages:
                self.text("Suite · "+record["designation"], size=8, bold=True)
                self.need(3.8)
            x=LEFT
            for cell,(_,width) in zip(cells,TABLE):
                _label(self.layout,cell[i] if i<len(cell) else "",x+1,self.base+self.y,
                       width-1,3.8,8,background=PALE if alternate else None)
                x+=width
            self.y+=3.8
        self.y+=2


def _registry(records,filters,summary,include_maps=False,basemap=None,kind="sans",editor_name=None,progress=None):
    pages=_RegistryPages(editor_name)
    groups=tuple(filters.get("groups",()))
    if not group_compatibility(groups) or len(set(groups))!=len(groups):
        raise ValueError("Regroupements patrimoniaux incompatibles.")
    active=sum(row["state_id"]=="actif" for row in records)
    pages.text(f"{len(records)} désordres distincts  ·  {active} actifs  ·  {len(records)-active} archivés",
               size=11,color=BLUE,bold=True,height=6)
    pages.text(summary,size=8,color=GRAY)
    if "communes" in groups:
        pages.text("Un désordre peut concerner plusieurs communes. Les effectifs de groupes ne s’additionnent pas.",
                   size=8,color=GRAY)
    terminal = terminal_groups(records, groups)
    for index, (path, rows) in enumerate(terminal, 1):
        if progress:
            progress("Mise en page des groupes", index, len(terminal))
        pages.table=False
        pages.subject=None
        bands=path or (("Sélection complète",len(rows)),)
        height=sum(5*len(_lines(title,CONTENT-4,9,bold=True))+5 for title,_ in bands)
        pages.need(height+26+(105 if include_maps else 0))
        for title,count in bands:
            for line in _lines(title+" · "+str(count),CONTENT-4,9,bold=True):
                pages.mark(line,5,9,QColor("#ffffff"),True,DARK_BLUE)
            pages.y+=3
        pages.subject=" › ".join(title for title,_ in bands)+f" · {len(rows)} désordres"
        if include_maps:
            layers,extent=group_disorder_layers(rows)
            item = map_block(pages,rows,layers,extent,basemap,kind,79,disorder=True)
            if item is not None:
                pages.maps.append(item)
        pages.headings()
        pages.table=True
        for i,row in enumerate(rows):
            pages.row(row,i%2==0,groups,path)
        pages.y+=4
    return pages


class _Catalogue(QgsAbstractLayoutIterator):
    """Construit et libère une fiche à la fois, dans un seul PDF QGIS."""

    def __init__(self, records, basemap, kind, scratch, progress, editor_name=None):
        super().__init__()
        self.records, self.basemap, self.kind = records, basemap, kind
        self.scratch, self.progress = scratch, progress
        self.editor_name = editor_name
        self.index, self.pages, self.current = 0, 0, None
        self.error = None

    def beginRender(self):
        return bool(self.records)

    def endRender(self):
        self.current = None
        return True

    def count(self):
        return len(self.records)

    def next(self):
        self.current = None
        # Une fiche ne partage jamais ses miniatures avec la suivante.
        for path in Path(self.scratch).glob("*.png"):
            path.unlink()
        if self.index >= self.count():
            return False
        if self.progress:
            self.progress("Rendu cartographique et export PDF — fiches de désordres",
                          self.index, self.count())
        try:
            self.current = _sheet(self.records[self.index], self.pages + 1, self.basemap,
                                  self.kind, self.scratch, self.editor_name)
        except Exception as error:
            self.error = error
            return False
        self.index += 1
        self.pages += self.current.pages
        return True

    def layout(self):
        return self.current.layout

    def filePath(self, base_path, extension):
        return base_path


def export_disorders(records, filters, summary, destination, *, detailed, albums,
                     map_background, progress=None, temporary_root=None, include_maps=False, editor_name=None):
    if not records:
        raise ValueError("Aucun désordre ne correspond aux filtres choisis.")
    configure_report_font()
    settings = QgsLayoutExporter.PdfExportSettings()
    settings.dpi = 150
    settings.textRenderFormat = Qgis.TextRenderFormat.AlwaysText
    if detailed:
        if progress:
            progress("Préparation du fond cartographique", 0, 0)
        with measure("surveillance_pdf.background"):
            basemap = background(map_background)
        with TemporaryDirectory(prefix="gemapi-rapport-photos-", dir=temporary_root) as scratch:
            iterator = _Catalogue(records, basemap, map_background, scratch, progress, editor_name)
            with (IgnNetworkProbe() if ENABLED and basemap else nullcontext()):
                with measure("surveillance_pdf.cartography_and_export"):
                    result, error = QgsLayoutExporter.exportToPdf(iterator, str(destination), settings)
            if iterator.error is not None:
                raise iterator.error
            pages = iterator.pages
    else:
        with measure("surveillance_pdf.registry_layout"):
            basemap = background(map_background) if include_maps else None
            registry = _registry(records, filters, summary, include_maps, basemap, map_background,
                                 editor_name, progress)
        with TemporaryDirectory(prefix="gemapi-registre-cartes-", dir=temporary_root) as scratch:
            if basemap is not None and registry.maps:
                # Comme le registre de prestations, rendre chaque cadre IGN
                # exactement une fois avant l'assemblage du PDF.
                if progress:
                    progress("Rendu cartographique", 0, len(registry.maps))
                with (IgnNetworkProbe() if ENABLED else nullcontext()):
                    rasterize_report_maps(registry.layout, registry.maps, scratch,
                                              0, len(registry.maps), progress)
            with measure("surveillance_pdf.export"):
                result = QgsLayoutExporter(registry.layout).exportToPdf(str(destination), settings)
        pages, error = registry.pages, None
    if result != QgsLayoutExporter.Success:
        raise RuntimeError(error or "QGIS n’a pas pu exporter le rapport des désordres.")
    if progress:
        progress("Finalisation du document", 0, 0)
    return pages
