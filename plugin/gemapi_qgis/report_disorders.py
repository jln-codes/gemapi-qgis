"""Fiches et registre de suivi composés avec le moteur PDF de QGIS."""

from contextlib import nullcontext
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

from qgis.PyQt.QtCore import QSize
from qgis.PyQt.QtGui import QColor
from qgis.core import (
    Qgis, QgsAbstractLayoutIterator, QgsGeometry, QgsLayoutExporter, QgsLayoutItemMap,
    QgsLayoutItemPage, QgsLayoutItemPicture, QgsLayoutPoint, QgsLayoutSize,
    QgsPrintLayout, QgsProject,
)

from .date_display import display_date as _date
from .perf import ENABLED, measure
from .photo_gallery import thumbnail
from .report_data import business_label
from .report_maps import IgnNetworkProbe, background, location_layers
from .report_pdf import (_attachment_lines, _label, configure_report_font, portrait_header, draw_map_legend,
                         BLUE, DARK_BLUE, GRAY, PALE, TABLE_HEADER_TEXT)
from .surveillance_report_data import GROUPS, group_compatibility

WHITE = QColor("#ffffff")
WIDTH, HEIGHT, LEFT, CONTENT, BOTTOM = 210, 297, 10, 190, 282
MAP_HEIGHT = 53
ROW_HEIGHT = 5
TABLE = (
    ("Désordre et rattachement", 72), ("Catégorie et type", 48),
    ("État", 22), ("Observation et urgence", 48),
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


class _Pages:
    def __init__(self, title, *, first_number=1):
        self.layout = QgsPrintLayout(QgsProject.instance())
        self.layout.initializeDefaults()
        self.title = title
        self.number = first_number - 1
        self.pages = 0
        self.overlays = []
        self.subject = None
        self.table = False
        self.new()

    def new(self):
        if self.pages:
            page = QgsLayoutItemPage(self.layout)
            self.layout.pageCollection().addPage(page)
        else:
            page = self.layout.pageCollection().page(0)
        page.setPageSize(QgsLayoutSize(WIDTH, HEIGHT))
        self.base = self.pages * (HEIGHT + 10)
        self.pages += 1
        self.number += 1
        portrait_header(self.layout, self.base, self.title,
                        f"Édité le {_date(date.today().isoformat())}")
        _label(self.layout, self.title, LEFT, self.base + 288, CONTENT - 35, 7, 7, GRAY)
        _label(self.layout, f"Page {self.number}", WIDTH - LEFT - 35, self.base + 288,
               35, 7, 7, GRAY)
        self.y = 34
        if self.subject:
            line = _lines(self.subject, CONTENT - 25, 9, bold=True)[0]
            self.mark(f"Suite · {line}", 7, 9, BLUE, bold=True, background=PALE)
        if self.table:
            self.headings()

    def need(self, height):
        if self.y + height > BOTTOM:
            self.new()

    def mark(self, text, height, size, color=None, bold=False, background=None, x=LEFT, width=CONTENT):
        _label(self.layout, text, x, self.base + self.y, width, height, size,
               color, bold, background)
        self.y += height

    def text(self, value, *, size=9, color=None, bold=False, height=ROW_HEIGHT, indent=0):
        if value is None or value == "":
            return
        for line in _lines(value, CONTENT - indent, size, bold=bold):
            self.need(height)
            self.mark(line, height, size, color, bold, x=LEFT + indent, width=CONTENT - indent)

    def section(self, text, *, keep=8):
        self.need(8 + keep)
        self.mark(text.upper(), 7, 9, BLUE, bold=True)
        self.y += 1

    def headings(self):
        self.need(7)
        x = LEFT
        for title, width in TABLE:
            _label(self.layout, title, x, self.base + self.y, width, 7, 8, TABLE_HEADER_TEXT, True, PALE)
            x += width
        self.y += 8

    def row(self, record, alternate):
        identity = record["designation"] + "\n" + record["parent"]
        values = (
            identity,
            (record["category"] or "—") + "\n" + (record["type"] or "—"),
            record["state"], (_date(record["latest_date"]) or "Jamais observé") +
            ("\n" + record["urgency"] if record["latest_date"] else ""),
        )
        cells = [_lines(value, width, 8) for value, (_, width) in zip(values, TABLE)]
        for index in range(max(map(len, cells))):
            self.need(4.5)
            x = LEFT
            for cell, (_, width) in zip(cells, TABLE):
                _label(self.layout, cell[index] if index < len(cell) else "", x, self.base + self.y,
                       width, 4.5, 8, background=PALE if alternate else None)
                x += width
            self.y += 4.5
        self.y += 1.5


def _map(pages, row, basemap, kind):
    with measure("surveillance_pdf.cartographic_layout"):
        sources = [(row["own_wkt"], "propre", "Désordre", "desordres")]
        if row.get("parent_wkt"):
            sources.append((row["parent_wkt"], "reference", "Patrimoine de rattachement",
                            row["parents"][0]["famille"]))
        layers, extent, _provenance = location_layers(
            row, CONTENT / MAP_HEIGHT, sources=sources, frame_own_geometry=True)
        if not layers:
            pages.text("Géométrie indisponible.", color=GRAY)
            return
        if len(layers) > 1 and not QgsGeometry.fromWkt(row["parent_wkt"]).intersects(
                QgsGeometry.fromRect(extent)):
            layers = layers[:1]
        pages.section("Localisation", keep=MAP_HEIGHT + 12)
        pages.overlays.extend(layers)
        item = QgsLayoutItemMap(pages.layout)
        pages.layout.addLayoutItem(item)
        item.attemptMove(QgsLayoutPoint(LEFT, pages.base + pages.y))
        item.attemptResize(QgsLayoutSize(CONTENT, MAP_HEIGHT))
        item.setCrs(layers[0].crs())
        item.setLayers(layers + ([basemap] if basemap else []))
        item.setKeepLayerSet(True)
        item.setFrameEnabled(True)
        item.zoomToExtent(extent)
        pages.y += MAP_HEIGHT + 1
        source = ("Sans fond cartographique" if kind == "sans" else
                  "© IGN – Géoplateforme" if basemap else "Fond IGN indisponible")
        pages.text(f"{source}  ·  1 : {round(item.scale()):,}".replace(",", " "), size=8, color=GRAY)
        pages.y = draw_map_legend(pages.layout, layers, LEFT, pages.base + pages.y, CONTENT) - pages.base + 2


def _photos(pages, photos, scratch):
    for offset in range(0, len(photos), 2):
        pair = photos[offset:offset + 2]
        width = (CONTENT - 6) / 2 if len(pair) == 2 else CONTENT
        images, captions = [], []
        for photo in pair:
            with measure("surveillance_pdf.photo_decode"):
                image, reason = thumbnail(photo["storage_key"], QSize(1150, 500))
                path = Path(scratch) / f"{photo['id']}.png"
                if image is not None and not image.save(str(path)):
                    raise OSError("Impossible de préparer une miniature pour le PDF.")
                images.append((path if image is not None else None, image, reason))
            caption = " · ".join(filter(None, (business_label(photo["designation"] or ""),
                         _date(photo["date_photo"]), photo["commentaire"])))
            captions.append(_lines(caption, width, 8) if caption else [])
        image_height = 50 if any(image is not None for _, image, _ in images) else 12
        caption_height = 4.5 * max(map(len, captions))
        pages.need(min(image_height + 1 + caption_height + 3, 210))
        for column, (path, image, reason) in enumerate(images):
            x = LEFT + column * (width + 6)
            y = pages.base + pages.y
            if image is None:
                _label(pages.layout, reason, x, y, width, image_height, 8, GRAY, background=PALE)
                continue
            ratio = min(width / image.width(), image_height / image.height())
            w, h = ratio * image.width(), ratio * image.height()
            picture = QgsLayoutItemPicture(pages.layout)
            pages.layout.addLayoutItem(picture)
            picture.attemptMove(QgsLayoutPoint(x + (width - w) / 2, y + image_height - h))
            picture.attemptResize(QgsLayoutSize(w, h))
            picture.setResizeMode(QgsLayoutItemPicture.Zoom)
            picture.setPicturePath(str(path))
        pages.y += image_height + 1
        for index in range(max(map(len, captions))):
            pages.need(4.5)
            for column, lines in enumerate(captions):
                if index < len(lines):
                    _label(pages.layout, lines[index], LEFT + column * (width + 6),
                           pages.base + pages.y, width, 4.5, 8, GRAY)
            pages.y += 4.5
        pages.y += 3


def _observation(pages, row, scratch):
    heading = _date(row["date_observation"]) + "  ·  " + (row["urgency"] or "Indéfini")
    pages.need(14)
    pages.text(heading, color=BLUE, bold=True)
    pages.text(row["designation"])
    for label, key in (("Suite à apporter", "action"), ("Commentaire", "commentaire")):
        if row[key] is not None and row[key] != "":
            pages.text(f"{label} : {row[key]}")
    if row["photos"]:
        _photos(pages, row["photos"], scratch)
    pages.y += 3


def _sheet(row, first_number, basemap, kind, scratch):
    pages = _Pages("Fiche de désordre", first_number=first_number)
    pages.subject = row["designation"]
    pages.section("Identification du désordre")
    pages.text(row["designation"], size=12, color=DARK_BLUE, bold=True, height=7)
    pages.text(_items(("État", row["state"]), ("Catégorie", row["category"]),
                      ("Type", row["type"])), color=BLUE)
    pages.text(_items(("Début", _date(row["date_debut"])), ("Fin", _date(row["date_fin"])),
                      ("Urgence actuelle", row["urgency"])))
    pages.text(row["parent"], bold=True)
    if len(row["parents"]) > 1:
        pages.text(_path(row), size=8, color=GRAY)
    pages.text(_items(("Côté", row["cote"]), ("Position", row["position"])))
    pages.text(_items(("Communes", ", ".join(label for _, label in row["communes"]))))
    pages.text(row["commentaire"])
    pages.y += 3
    _map(pages, row, basemap, kind)
    pages.section("Observations")
    if row["observations"]:
        for observation in row["observations"]:
            _observation(pages, observation, scratch)
    else:
        pages.text("Ce désordre n’a encore fait l’objet d’aucune observation.")
    return pages


def _registry(records, filters, summary):
    pages = _Pages("Rapport synthétique des désordres")
    groups = tuple(filters.get("groups", ()))
    if not group_compatibility(groups) or len(set(groups)) != len(groups):
        raise ValueError("Regroupements patrimoniaux incompatibles.")
    active = sum(row["state_id"] == "actif" for row in records)
    pages.text(f"{len(records)} désordres distincts  ·  {active} actifs  ·  {len(records) - active} archivés",
               size=11, color=BLUE, bold=True, height=6)
    pages.text(summary, size=8, color=GRAY)
    if "communes" in groups:
        pages.text("Un désordre peut concerner plusieurs communes. Les effectifs de groupes ne s’additionnent pas.",
                   size=8, color=GRAY)
    pages.y += 4
    pages.headings()
    pages.table = True
    sections = grouped(records, groups) if groups else ((0, None, len(records), records),)
    for depth, title, count, rows in sections:
        if title:
            pages.need(20)
            pages.text(f"{title}  ·  {count}", color=BLUE, bold=True, indent=depth * 4)
        if rows:
            for index, row in enumerate(rows):
                pages.row(row, index % 2 == 0)
    return pages


class _Catalogue(QgsAbstractLayoutIterator):
    """Construit et libère une fiche à la fois, dans un seul PDF QGIS."""

    def __init__(self, records, basemap, kind, scratch, progress):
        super().__init__()
        self.records, self.basemap, self.kind = records, basemap, kind
        self.scratch, self.progress = scratch, progress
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
                                  self.kind, self.scratch)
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
                     map_background, progress=None, temporary_root=None):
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
            iterator = _Catalogue(records, basemap, map_background, scratch, progress)
            with (IgnNetworkProbe() if ENABLED and basemap else nullcontext()):
                with measure("surveillance_pdf.cartography_and_export"):
                    result, error = QgsLayoutExporter.exportToPdf(iterator, str(destination), settings)
            if iterator.error is not None:
                raise iterator.error
            pages = iterator.pages
    else:
        with measure("surveillance_pdf.registry_layout"):
            registry = _registry(records, filters, summary)
        with measure("surveillance_pdf.export"):
            result = QgsLayoutExporter(registry.layout).exportToPdf(str(destination), settings)
        pages, error = registry.pages, None
    if result != QgsLayoutExporter.Success:
        raise RuntimeError(error or "QGIS n’a pas pu exporter le rapport des désordres.")
    if progress:
        progress("Finalisation du document", 0, 0)
    return pages
