"""Observations et bilans analytiques 08B, calculés à la demande."""
from decimal import Decimal, Inexact, MAX_EMAX, MIN_EMIN, localcontext
from html import escape

from .linked_objects import SUPPORTS
from .record import TARGETS
from .report_data import format_measure
from .watercourse_labels import section_label_sql


TITLES = {"visits": "Observations du patrimoine", "sectors": "Bilan des tronçons virtuels"}
NOUNS = {"visits": "observation(s)", "sectors": "digue(s)"}


def visits(db):
    branches = []
    for family, target in TARGETS.items():
        if family == "cours_eau":
            continue
        joins = ""
        name = f"o.{target.name}"
        if family == "ah_sections":
            name = section_label_sql()
            joins = " JOIN ah a ON a.id=o.ah_id LEFT JOIN cours_eau r ON r.id=a.cours_eau_id"
        branches.append(
            f"SELECT o.id,'{family}' AS famille,{name} AS nom FROM {family} o{joins}")
    kind = "CASE " + " ".join(
        f"WHEN coalesce(v.{t.fk},d.{t.fk}) IS NOT NULL THEN '{key}'"
        for key, t in TARGETS.items() if key != "cours_eau") + " END"
    fk = ",".join(f"v.{t.fk},d.{t.fk}" for key, t in TARGETS.items() if key != "cours_eau")
    sql = f"""
        WITH patrimoine AS ({' UNION ALL '.join(branches)})
        SELECT v.id,v.date_observation,v.observateur,v.designation,d.id,d.designation,
               o.famille,o.id,o.nom,(SELECT COUNT(*) FROM photos f WHERE f.observation_id=v.id)
        FROM observations v LEFT JOIN desordres d ON d.id=v.desordre_id
        JOIN patrimoine o ON o.id=coalesce({fk}) AND o.famille={kind}
        ORDER BY v.date_observation,v.id"""
    fields = ("id", "date", "observateur", "designation", "desordre_id", "desordre",
              "famille", "objet_id", "nom", "photos")
    return [dict(zip(fields, row)) for row in db.executeSql(sql)]


def _quantity_total(amounts):
    """Aligner les décimales de l’unité et réserver les chiffres de retenue."""
    nonzero = [amount for amount in amounts if amount]
    if not nonzero:
        return "0"
    if len(nonzero) == 1:
        return str(nonzero[0])
    highest = max(amount.adjusted() for amount in nonzero)
    lowest = min(amount.as_tuple().exponent for amount in nonzero)
    precision = highest - lowest + 1 + len(str(len(nonzero)))
    # Une notation exponentielle SQLite très compacte peut représenter un écart
    # de milliards de chiffres. Garder la somme exacte sous forme d’expression
    # évite de matérialiser tous les zéros dans le document.
    if precision > 10000:
        return " + ".join(f"({amount})" for amount in nonzero)
    with localcontext() as ctx:
        ctx.prec, ctx.Emin, ctx.Emax = precision, MIN_EMIN, MAX_EMAX
        ctx.traps[Inexact] = True
        return str(sum(nonzero[1:], nonzero[0]))


def sector_balances(db):
    """Le total de digue est établi avant tout croisement avec les secteurs."""
    links = ["SELECT id,digue_id FROM prestations WHERE digue_id IS NOT NULL"]
    for key, parents in SUPPORTS.items():
        if "digues" in parents:
            links.append(f"SELECT p.id,o.digue_id FROM prestations p JOIN {key} o "
                         f"ON o.id=p.{TARGETS[key].fk} WHERE o.digue_id IS NOT NULL")
    linked = "WITH cible AS (" + " UNION ".join(links) + ") "
    result = {
        uid: {"id": uid, "nom": name, "count": 0, "points": 0, "longueur": 0.,
              "surface": 0., "parties": 0, "quantites": {}, "quantites_non_finies": [], "secteurs": []}
        for uid, name in db.executeSql("SELECT id,designation FROM digues ORDER BY designation,id")}
    for uid, points, length, area, quantity, unit, parts in db.executeSql(
            linked + "SELECT c.digue_id,p.nombre_points,p.longueur_m,p.surface_m2,p.quantite,p.unite,ST_NumGeometries(p.geom) "
            "FROM cible c JOIN prestations p ON p.id=c.id ORDER BY p.id"):
        row = result[uid]
        row["count"] += 1
        row["parties"] += parts or 0
        row["points"] += points or 0
        row["longueur"] += length or 0
        row["surface"] += area or 0
        if quantity is not None:
            unit = unit or "sans unité"
            amount = Decimal(str(quantity))
            if amount.is_finite():
                amounts = row["quantites"]
                amounts.setdefault(unit, []).append(amount)
            else:
                row["quantites_non_finies"].append(f"{quantity} {unit}")
    for row in result.values():
        row["quantites"] = {unit: _quantity_total(values) for unit, values in sorted(row["quantites"].items())}
    sql = linked + """
        , decoupage AS (
            SELECT s.*,NOT EXISTS (SELECT 1 FROM troncons_virtuels next WHERE next.digue_id=s.digue_id AND next.debut_m=s.fin_m) AS terminal
            FROM qgis_troncons_virtuels_carte s JOIN digues d ON d.id=s.digue_id
        ), intersections AS (
            SELECT s.id,p.id AS evenement,ST_UnaryUnion(ST_Intersection(p.geom,s.geom)) AS g,
                   s.terminal,ST_EndPoint(s.geom) AS fin
            FROM decoupage s JOIN cible c ON c.digue_id=s.digue_id
            JOIN prestations p ON p.id=c.id WHERE ST_Intersects(p.geom,s.geom)=1
        ), contacts AS (
            SELECT id,evenement,ST_CollectionExtract(g,1) AS ponctuels,ST_Length(g) AS longueur,
                   terminal,fin FROM intersections
        ), mesures AS (
            SELECT id,evenement,coalesce(ST_NumGeometries(ponctuels),0)
                   - CASE WHEN NOT terminal AND ST_Intersects(ponctuels,fin)=1 THEN 1 ELSE 0 END AS points,
                   coalesce(longueur,0) AS longueur FROM contacts
        )
        SELECT s.digue_id,s.id,s.debut_m,s.fin_m,count(DISTINCT m.evenement),
               coalesce(sum(m.points),0),coalesce(sum(m.longueur),0)
        FROM decoupage s LEFT JOIN mesures m ON m.id=s.id AND (m.points>0 OR m.longueur>0)
        GROUP BY s.id ORDER BY s.digue_id,s.debut_m"""
    for uid, sector, start, end, count, points, length in db.executeSql(sql):
        result[uid]["secteurs"].append(dict(id=sector, debut=start, fin=end, count=count,
                                            points=points, longueur=length))
    return list(result.values())


def analytics_pdf(kind, records, destination):
    """Une table multipage avec répétition des en-têtes et texte sélectionnable."""
    from qgis.PyQt.QtCore import QMarginsF
    from qgis.PyQt.QtGui import QFont, QPageLayout, QPageSize, QPdfWriter, QTextDocument
    from .report_pdf import configure_report_font
    font_family = configure_report_font()["selected"]

    def cell(value):
        return "<td>" + escape(str(value if value is not None else "—")) + "</td>"

    def table(headers, rows):
        return ("<table cellspacing='0' cellpadding='5'><thead><tr>"
                + "".join("<th>" + escape(h) + "</th>" for h in headers)
                + "</tr></thead><tbody>" + "".join("<tr>" + "".join(cell(v) for v in row)
                                                    + "</tr>" for row in rows) + "</tbody></table>")

    if kind == "visits":
        content = table(("Date et observateur", "Patrimoine concerné", "Observation", "Photos"),
                        ((f"{r['date'] or '—'} · {r['observateur'] or '—'}",
                          f"{TARGETS[r['famille']].label} · {r['nom'] or r['objet_id']}",
                          (f"Désordre · {r['desordre'] or r['desordre_id']}"
                           if r["desordre_id"] else "Observation directe") + " · " + (r["designation"] or "—"),
                          r["photos"]) for r in records))
    else:
        content = "<p>Les quantités déclarées sont regroupées par unité sur la digue entière. Chaque tronçon virtuel compte les interventions dont l’emprise rencontre sa ligne.</p>"
        for r in records:
            quantities = ", ".join(value + " " + unit for unit, value in r["quantites"].items()) or "—"
            content += ("<h2>" + escape(r["nom"] or r["id"]) + "</h2><p>"
                        + f"{r['count']} fiche(s) · {r['parties']} partie(s) géométrique(s) · {r['points']} point(s) · "
                        + format_measure(r["longueur"]) + " m · " + format_measure(r["surface"])
                        + " m²<br/>Quantités déclarées · " + escape(quantities) + "</p>")
            if r["quantites_non_finies"]:
                content += "<p>Quantités non sommables · " + escape(", ".join(r["quantites_non_finies"])) + "</p>"
            if r["secteurs"]:
                content += table(("Début (m)", "Fin (m)", "Prestations", "Points", "Intersection (m)"),
                                 ((format_measure(s["debut"]), format_measure(s["fin"]), s["count"],
                                   s["points"], format_measure(s["longueur"])) for s in r["secteurs"]))
            else:
                content += "<p>Aucun tronçon virtuel défini.</p>"
    writer = QPdfWriter(str(destination))
    writer.setResolution(96)
    writer.setTitle(TITLES[kind])
    writer.setPageSize(QPageSize(QPageSize.A4))
    writer.setPageMargins(QMarginsF(16, 16, 16, 16), QPageLayout.Millimeter)
    doc = QTextDocument()
    doc.setDefaultFont(QFont(font_family, 10))
    doc.setDefaultStyleSheet("body { font-size: 10pt; color: #233844; } th { background: #dcece9; }"
                             " h1, h2 { color: #23594f; } td { border-bottom: 1px solid #cccccc; }")
    doc.setHtml("<html><body><h1>" + TITLES[kind] + "</h1>" + content + "</body></html>")
    from qgis.PyQt.QtCore import QSizeF
    doc.setPageSize(QSizeF(writer.width(), writer.height()))
    pages = doc.pageCount()
    doc.print_(writer)
    return pages
