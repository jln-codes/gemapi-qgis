"""Composition A4 commune aux fiches métier, avec mesure du contenu."""
from datetime import date
from pathlib import Path, PureWindowsPath
import re
from uuid import uuid4

from qgis.PyQt.QtCore import Qt, QSize
from qgis.PyQt.QtGui import QImageReader, QImageIOHandler
from qgis.core import (QgsLayoutItemMap, QgsLayoutItemPage, QgsLayoutItemPicture,
                       QgsLayoutPoint, QgsLayoutSize, QgsPrintLayout, QgsProject)

from .date_display import display_date
from .photo_paths import resolve_photo, project_file
from .photo_gallery import thumbnail
from .report_data import business_label
from .report_maps import orient_map, map_decorations
from .report_pdf import (_attachment_lines, _label, portrait_header, draw_map_legend,
                         BLUE, DARK_BLUE, GRAY, PALE)

LEFT, WIDTH, TOP, BOTTOM = 10, 190, 33, 282
LINE = 4.5

def demo_report():
    path=project_file()
    return bool(path and Path(path).name=="prestations_demo.qgz" and (Path(path).parent/"montagny.sqlite").is_file())


class Pages:
    def __init__(self, title, *, first_number=1, editor=None, generated_on=None, dpi=150):
        self.layout = QgsPrintLayout(QgsProject.instance())
        self.layout.initializeDefaults()
        self.title = title
        self.editor = editor
        self.generated_on = generated_on or date.today().strftime("%d/%m/%Y")
        self.number = first_number-1
        self.pages = 0
        self.subject = None
        self.page_labels = []
        self.overlays = []
        self.dpi = dpi

    @property
    def remaining(self):
        return BOTTOM-self.y

    def new(self, *, subject=None, continued=False):
        if subject is not None:
            self.subject = subject
        if self.pages:
            page = QgsLayoutItemPage(self.layout)
            self.layout.pageCollection().addPage(page)
        else:
            page = self.layout.pageCollection().page(0)
        page.setPageSize(QgsLayoutSize(210,297))
        self.base = self.pages*307
        self.pages += 1
        self.number += 1
        subtitle = (f"Édité par {self.editor} le {self.generated_on}" if self.editor
                    else f"Édité le {self.generated_on} · Identité non renseignée")
        portrait_header(self.layout, self.base, self.title, subtitle)
        _label(self.layout,"Montagny · Données de démonstration" if demo_report() else self.title,LEFT,self.base+288,150,6,7,GRAY)
        self.page_labels.append(_label(self.layout,f"Page {self.number}",164,self.base+288,36,6,7,GRAY))
        self.y = TOP
        if continued and self.subject:
            lines = _attachment_lines("Suite · "+self.subject, WIDTH, 9, bold=True)
            for line in lines[:3]:
                self.mark(line, 5, 9, DARK_BLUE, True, PALE)

    def need(self,h):
        if h > self.remaining and self.y > TOP:
            self.new(continued=True)

    def mark(self,text,height,size=9,color=None,bold=False,background=None,x=LEFT,width=WIDTH):
        _label(self.layout,text,x,self.base+self.y,width,height,size,color,bold,background)
        self.y += height

    def text(self,value,*,size=9,color=None,bold=False,height=LINE,indent=0):
        if value is None or value == "":
            return
        for line in _attachment_lines(str(value),WIDTH-indent,size,bold=bold):
            self.need(height)
            self.mark(line,height,size,color,bold,x=LEFT+indent,width=WIDTH-indent)

    def section(self,text,keep=8):
        self.need(7+keep)
        self.mark(text.upper(),7,9,BLUE,True)

    def card(self,designation,pairs,details):
        """Bloc teinté, deux couples libellé/valeur ou texte sur toute la largeur."""
        self.need(22)
        self.mark("IDENTIFICATION",6,9,BLUE,True,PALE)
        for line in _attachment_lines(designation or "Sans désignation",WIDTH-8,12,bold=True):
            self.need(6)
            self.mark(line,6,12,DARK_BLUE,True,PALE)
        def fields(cells):
            # Mesurer indépendamment chaque valeur, conserver les lignes entières.
            widths = [w for _,_,w in cells]
            prepared = [(_attachment_lines(k if v else "",34,8,bold=True),
                         _attachment_lines(str(v),w-37,9)) for k,v,w in cells]
            count = max(max(len(k),len(v)) for k,v in prepared)
            for i in range(count):
                self.need(LINE)
                _label(self.layout,"",LEFT,self.base+self.y,WIDTH,LINE,background=PALE)
                x=LEFT+2
                for (keys,values),w in zip(prepared,widths):
                    if i < len(keys):
                        _label(self.layout,keys[i],x,self.base+self.y,34,LINE,8,GRAY,True)
                    if i < len(values):
                        _label(self.layout,values[i],x+35,self.base+self.y,w-37,LINE,9)
                    x += w
                self.y += LINE
            self.need(1)
            self.mark("",1,background=PALE)
        for a,b,c,d in pairs:
            if b not in (None,"") or d not in (None,""):
                fields([(a,b or "",115),(c,d or "",75)])
        for k,v in details:
            if v not in (None,""):
                fields([(k,v,190)])
        self.y += 3


def record_photos(record):
    if "photos" in record:
        return record["photos"]
    # Appels directs de l'export, notamment les bancs de rendu.
    return [{"storage_key":record.get(f"photo_{i}"),"commentaire":record.get(f"photo_{i}_commentaire"),
             "date_photo":record.get(f"photo_{i}_date")}
            for i in (1,2) if record.get(f"photo_{i}") or record.get(f"photo_{i}_missing")]


def photo_entries(photos, scratch=None, observation=None, visit_name=None):
    """Résoudre sans réécrire les références. Un fichier absent garde son diagnostic."""
    entries=[]
    for number,photo in enumerate(photos,1):
        reference=photo.get("storage_key")
        path=resolve_photo(reference)
        dimensions=None
        if path:
            reader=QImageReader(str(path))
            reader.setAutoTransform(True)
            if reader.canRead() and reader.size().isValid():
                dims=reader.size()
                if reader.transformation()!=QImageIOHandler.TransformationNone and scratch:
                    image,_=thumbnail(reference,QSize(2400,2400))
                    if image is not None:
                        target=Path(scratch)/f"{uuid4().hex}.png"
                        if image.save(str(target)):
                            path,dims=target,image.size()
                dimensions=(dims.width(),dims.height())
        comment=photo.get("commentaire")
        if demo_report() and comment=="Illustration synthétique fictive du scénario Montagny.":
            comment=""
        shot_date=photo.get("date_photo")
        caption=" · ".join(filter(None,(
            "Visite du "+display_date(observation) if observation else "",
            business_label(visit_name) if visit_name else "",
            business_label(photo.get("designation") or ""),
            display_date(shot_date) if shot_date!=observation else "",comment)))
        if not dimensions and reference:
            name=PureWindowsPath(str(reference)).name
            name=re.sub(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", "", name, flags=re.I).strip(" _-")
            caption=" · ".join(filter(None,(caption,business_label(name))))
        if not caption:
            caption=f"Photographie {number}"
        entries.append((path if dimensions else None,dimensions,caption))
    return entries


def available_count(entries):
    return sum(path is not None for path,_,_ in entries)


def photos(pages,entries,*,heading=None,row_limit=None):
    """Rangées mesurées, reliquat centré, légendes conservées."""
    # Les diagnostics ont leur place sans réserver un emplacement image vide.
    available=[e for e in entries if e[0]]
    unavailable=[caption for path,_,caption in entries if not path]
    for caption in unavailable:
        pages.text("Photographie indisponible · "+caption,size=8,color=GRAY)
    if not available:
        return
    rows=[available[i:i+2] for i in range(0,len(available),2)]
    if heading:
        first_width = (WIDTH-4)/2 if len(rows[0]) == 2 else WIDTH
        caption_height = max(len(_attachment_lines(c, first_width-2, 8))
                             for _, _, c in rows[0]) * 4
        pages.section(heading, keep=min(200, 44 + caption_height))
    while rows:
        # Combien de rangées tiennent à une taille utile, après légendes ?
        def measure(row):
            cell=(WIDTH-4)/2 if len(row)==2 else WIDTH
            captions=[_attachment_lines(c,cell-2,8) for _,_,c in row]
            natural=[min(cell/w,25.4/pages.dpi)*h for _,(w,h),_ in row]
            return cell,captions,max(natural),min(40,max(natural)),4*max(map(len,captions))+4
        measured=[measure(row) for row in rows]
        count=0
        required=0
        for _,_,_,minimum,caption_h in measured:
            if required+minimum+caption_h > pages.remaining:
                break
            required+=minimum+caption_h
            count+=1
        if not count:
            if pages.remaining < 210:
                pages.new(continued=True)
                if heading:
                    pages.section(heading+" · suite")
                continue
            # Une légende exceptionnellement longue se poursuit après la rangée.
            count=1
        chosen=measured[:count]
        caps=sum(m[4] for m in chosen)
        # Répartir la place entre les rangées choisies ; une image minuscule
        # n'est jamais agrandie au-delà de sa résolution source.
        budget=max(40,(pages.remaining-caps)/count)
        if row_limit is not None:
            budget=min(budget,row_limit)
        for _ in range(count):
            row=rows.pop(0)
            cell,captions,natural,_,caption_h=measure(row)
            target=min(natural,budget,max(10,pages.remaining-8))
            drawn=[]
            for j,(path,(w,h),caption) in enumerate(row):
                scale=min(cell/w,target/h,25.4/pages.dpi)
                iw,ih=w*scale,h*scale
                x=LEFT+j*(cell+4)+(cell-iw)/2
                picture=QgsLayoutItemPicture(pages.layout)
                pages.layout.addLayoutItem(picture)
                picture.setPicturePath(str(path))
                picture.setResizeMode(QgsLayoutItemPicture.Zoom)
                picture.attemptMove(QgsLayoutPoint(x,pages.base+pages.y))
                picture.attemptResize(QgsLayoutSize(iw,ih))
                drawn.append(ih)
            # Garder la première légende à proximité de sa photo, puis faire
            # suivre les légendes très longues avec rappel de leur identité.
            image_y=pages.y
            image_end=image_y+max(drawn)
            short_lines=min(max(map(len,captions)),int(max(0,(pages.remaining-max(drawn)-2)/4)))
            for j,lines in enumerate(captions):
                for i,text in enumerate(lines[:short_lines]):
                    label=_label(pages.layout,text,LEFT+j*(cell+4),pages.base+image_y+drawn[j]+1+i*4,
                                 cell,4,8,GRAY)
                    label.setHAlign(Qt.AlignHCenter)
            pages.y=max(image_end,max(image_y+h+1+min(len(c),short_lines)*4 for h,c in zip(drawn,captions)))+3
            for j,lines in enumerate(captions):
                if len(lines)>short_lines:
                    pages.text("Légende photographie "+str(j+1)+" · suite",bold=True,size=8)
                    for text in lines[short_lines:]:
                        pages.text(text,size=8,color=GRAY)
        if rows:
            pages.new(continued=True)
            if heading:
                pages.section(heading+" · suite")


def map_source(kind,basemap):
    if kind=="sans":return "Sans fond cartographique"
    if not basemap:return "Fond IGN indisponible"
    return "© IGN – Géoplateforme ("+("Plan Épuré" if kind=="epure" else "Orthophotographies")+")"


def map_block(pages,records,layers,extent,basemap,kind,height,*,disorder=False,heading=True):
    if not layers or extent is None:
        pages.text("Aucune géométrie localisable",color=GRAY)
        return
    if heading:
        pages.section("Localisation",keep=height+20)
    else:
        pages.need(height+20)
    pages.overlays.extend(layers)
    item=QgsLayoutItemMap(pages.layout)
    pages.layout.addLayoutItem(item)
    item.attemptMove(QgsLayoutPoint(LEFT,pages.base+pages.y))
    item.attemptResize(QgsLayoutSize(WIDTH,height))
    item.setCrs(layers[0].crs())
    item.setLayers(layers+([basemap] if basemap is not None else []))
    item.setKeepLayerSet(True)
    item.setFrameEnabled(True)
    item.zoomToExtent(extent)
    orient_map(item,records,disorder=disorder)
    pages.y+=height
    pages.y=map_decorations(pages.layout,item,LEFT,pages.base+pages.y,WIDTH,map_source(kind,basemap))-pages.base
    pages.y=draw_map_legend(pages.layout,layers,LEFT,pages.base+pages.y,WIDTH)-pages.base+2
    return item


def album_requirements(entries,dpi=150):
    """Minimum de lecture et nombre de rangées, hors section et observation."""
    images=[e for e in entries if e[0]]
    total=sum(4*len(_attachment_lines("Photographie indisponible · "+e[2],WIDTH,8)) for e in entries if not e[0])
    rows=0
    for i in range(0,len(images),2):
        pair=images[i:i+2]
        cell=(WIDTH-4)/2 if len(pair)==2 else WIDTH
        natural=max(min(cell/w,25.4/dpi)*h for _,(w,h),_ in pair)
        total+=min(40,natural)+4*max(len(_attachment_lines(c,cell-2,8)) for _,_,c in pair)+4
        rows+=1
    return total,rows
