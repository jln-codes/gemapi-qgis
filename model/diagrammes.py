"""Représenter les clés étrangères du catalogue installé, y compris les contrôles différés."""
import argparse
from contextlib import closing
from pathlib import Path
import re
from .profils import GEMAPI, TITLES, identify, profile_sql, read_catalogue

from reportlab.graphics import renderPDF, renderSVG
from reportlab.graphics.shapes import Drawing, Group, Line, Polygon, Rect, String
from reportlab.lib import colors
from reportlab.pdfgen.canvas import Canvas

MODEL = Path(__file__).resolve().parent
BLUE = colors.HexColor("#194a60")
INK = colors.HexColor("#19333b")
TEAL = colors.HexColor("#267c78")
WIDTH, HEIGHT = 842, 595


def catalogue(db):
    ddl = profile_sql(*identify(db))
    names = re.findall(r"^CREATE TABLE (\w+)\s*\(", ddl, re.M | re.I)
    graph = {}
    for table in sorted(names):
        fields = {r[1]: r for r in db.execute(f'PRAGMA table_xinfo("{table}")')}
        unique = {r[1] for r in fields.values() if r[5]}
        for _, name, is_unique, *_ in db.execute(f'PRAGMA index_list("{table}")'):
            columns = list(db.execute(f'PRAGMA index_info("{name}")'))
            if is_unique and len(columns) == 1:
                unique.add(columns[0][2])
        links = []
        for _, _, parent, field, key, *_ in db.execute(f'PRAGMA foreign_key_list("{table}")'):
            links.append((field, parent, key, bool(fields[field][3]), field in unique))
        graph[table] = sorted(links)
    return graph


def diagrams(db, output):
    graph = catalogue(db)
    edition, version = (db.execute(f"PRAGMA {p}").fetchone()[0] for p in ("application_id", "user_version"))
    profile, srid = identify(db)
    if profile != GEMAPI and output.resolve() == MODEL:
        raise ValueError("Choisir --sortie hors du dossier des diagrammes canoniques.")
    title = TITLES[profile]
    caption = f"{title}  /  EPSG:{srid}  /  schéma {version}  /  application {edition}"
    mmd = ["erDiagram"]
    cards = []
    for table, relations in graph.items():
        mmd.append(f'    {table} {{')
        for _, field, typ, _, _, pk, _ in db.execute(f'PRAGMA table_xinfo("{table}")'):
            flag = " PK" if pk else " FK" if any(r[0] == field for r in relations) else ""
            mmd.append(f"        {typ or 'BLOB'} {field}{flag}")
        mmd.append("    }")
        for field, parent, key, required, unique in relations:
            mmd.append(f'    {parent} {"||" if required else "|o"}--{"o|" if unique else "o{"} {table} : "{field}"')
        cards.append((table, relations))
    (output / "schema.mmd").write_text("\n".join(mmd) + "\n", encoding="utf-8")
    pages = []
    page = None
    y = 0
    for table, relations in cards:
        height = 37 + 15 * max(1, len(relations))
        if page is None or y - height < 42:
            page = Drawing(WIDTH, HEIGHT)
            pages.append(page)
            page.add(String(32, HEIGHT-42, "Relations du modèle", fontName="Helvetica-Bold", fontSize=22, fillColor=INK))
            page.add(String(32, HEIGHT-62, caption, fontName="Helvetica", fontSize=10, fillColor=TEAL))
            y = HEIGHT - 85
        page.add(Rect(32, y-height+5, WIDTH-64, height-7, strokeColor=colors.HexColor("#c1d5d9"), fillColor=colors.white))
        page.add(String(45, y-18, table, fontName="Helvetica-Bold", fontSize=12, fillColor=BLUE))
        if any(c[1] == "contribue_emprise" for c in db.execute(f'PRAGMA table_info("{table}")')):
            page.add(String(360, y-18, "contribue_emprise    0 = lien informatif    1 = source de la capture",
                            fontName="Helvetica", fontSize=10, fillColor=TEAL))
        if not relations:
            page.add(String(45, y-36, "Aucune clé étrangère sortante", fontName="Helvetica", fontSize=9, fillColor=INK))
        for i, (field, parent, key, required, unique) in enumerate(relations):
            line = y-36-i*15
            page.add(String(52, line, field, fontName="Helvetica", fontSize=9, fillColor=INK))
            page.add(Line(285,line+3,346,line+3,strokeColor=TEAL))
            page.add(Polygon([346,line+3,340,line+6,340,line],strokeColor=TEAL,fillColor=TEAL))
            page.add(String(360,line,f"{parent}.{key}",fontName="Helvetica", fontSize=9,fillColor=INK))
            page.add(String(585,line,("obligatoire" if required else "facultative") + (" · unique" if unique else ""),fontName="Helvetica", fontSize=9,fillColor=TEAL))
        y -= height+3
    pdf = Canvas(str(output/"schema.pdf"), pagesize=(WIDTH, HEIGHT), invariant=1)
    pdf.setTitle(caption)
    full = Drawing(WIDTH, HEIGHT*len(pages))
    for number, sheet in enumerate(pages, 1):
        sheet.add(String(WIDTH-82, 22, f"{number} / {len(pages)}", fontName="Helvetica", fontSize=9, fillColor=INK))
        renderPDF.draw(sheet,pdf,0,0)
        pdf.showPage()
        group = Group(*sheet.contents)
        group.translate(0,(len(pages)-number)*HEIGHT)
        full.add(group)
    pdf.save()
    renderSVG.drawToFile(full,str(output/"schema.svg"))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("database", type=Path)
    cli.add_argument("--sortie", type=Path, default=MODEL)
    args = cli.parse_args()
    with closing(read_catalogue(args.database)) as db:
        diagrams(db,args.sortie)
