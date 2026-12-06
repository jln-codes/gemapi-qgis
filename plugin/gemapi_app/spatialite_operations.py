"""Commandes d'écriture du modèle, sur une connexion réservée à l'opération."""
from uuid import uuid4

from .spatialite import transaction

REFS = {"digues_reperes": ("riviere_id", "geom_riviere_signature"),
        "ah_sections": ("cours_eau_id", "geom_cours_eau_signature")}


_UNCHANGED = object()


class Conflit(ValueError):
    """Le support, l'identité ou la version a changé depuis la lecture."""


def reference(db, table, values, signature_attendue=None):
    """Calculer l'instantané sur la ligne verrouillée par BEGIN IMMEDIATE."""
    if not db.in_transaction:
        raise ValueError("Transaction d’écriture requise")
    axis, signature = REFS[table]
    row = db.execute(f"""SELECT signature, ST_Line_Substring(ligne,:debut_fraction,:fin_fraction)
        FROM _axes WHERE id=:{axis} AND admissible""", values).fetchone()
    if not row or row[1] is None or (signature_attendue is not None and row[0] != signature_attendue):
        raise Conflit("Axe modifié ou référence inadmissible")
    result = {**values, signature: row[0], "geom_reference": row[1]}
    if table == "ah_sections":
        result["valide_par"], result["date_validation"] = db.execute("SELECT auteur,instant FROM _ecriture WHERE id=1").fetchone()
    return result


def insert(db, table, values):
    if not table.isidentifier() or not all(field.isidentifier() for field in values):
        raise ValueError("Identifiant de table ou de colonne incorrect")
    fields = ",".join(values)
    placeholders = ",".join("?" for _ in values)
    db.execute(f"INSERT INTO {table} ({fields}) VALUES ({placeholders})", tuple(values.values()))


def section_enregistrer(db, ah_id, cours_eau_id, debut, fin, signature, *, identifiant=None,
                        revision=0, commentaire=_UNCHANGED):
    if not signature:
        raise Conflit("Signature de prévisualisation requise")
    with transaction(db):
        values = reference(db, "ah_sections", dict(ah_id=ah_id, cours_eau_id=cours_eau_id,
                           debut_fraction=debut, fin_fraction=fin), signature)
        if commentaire is not _UNCHANGED:
            values["commentaire"] = commentaire
        if identifiant is None and revision == 0:
            identifiant = str(uuid4())
            insert(db, "ah_sections", dict(id=identifiant, **values))
        else:
            assignments = ",".join(f"{key}=:{key}" for key in values)
            row = db.execute(f"UPDATE ah_sections SET {assignments}, revision_validation=revision_validation+1 "
                             "WHERE id=:id AND revision_validation=:rev", dict(values,id=identifiant,rev=revision))
            if row.rowcount != 1:
                raise Conflit("Révision de section périmée")
    return identifiant


def _check_digue(db, digue, repere, revision, modification):
    current = db.execute("""SELECT r.id,coalesce(r.revision_validation,0),d.date_modification
        FROM digues d LEFT JOIN digues_reperes r ON r.digue_id=d.id WHERE d.id=?""",(digue,)).fetchone()
    if current != (repere, revision, modification):
        raise Conflit("Digue ou repère modifié")


def digue_enregistrer(db, *, systeme, nom, riviere, rive, debut, fin, signature,
                      identifiant_externe=None, commentaire=None, digue=None, repere=None,
                      revision=0, modification=None):
    if riviere and not signature:
        raise Conflit("Signature de prévisualisation requise")
    if repere is not None and not riviere:
        raise ValueError("Un repère existant doit conserver un cours d’eau.")
    with transaction(db):
        values = None
        if riviere:
            values = reference(db, "digues_reperes", dict(riviere_id=riviere, rive=rive,
                               debut_fraction=debut, fin_fraction=fin), signature)
        parent = dict(nom=nom, systeme_endiguement_id=systeme,
                      identifiant_externe=identifiant_externe, commentaire=commentaire)
        if digue is None:
            if repere is not None or revision != 0:
                raise Conflit("Nouvelle digue avec un repère existant")
            digue = str(uuid4())
            insert(db, "digues", dict(parent,id=digue))
        else:
            _check_digue(db,digue,repere,revision,modification)
            changed = " OR ".join(f"{key} IS NOT :{key}" for key in parent)
            assignments = ",".join(f"{key}=:{key}" for key in parent)
            db.execute(f"UPDATE digues SET {assignments} WHERE id=:id AND ({changed})",dict(parent,id=digue))
        if values is not None and repere is None:
            repere = str(uuid4())
            insert(db, "digues_reperes", dict(values,id=repere,digue_id=digue))
        elif values is not None:
            assignments = ",".join(f"{key}=:{key}" for key in values)
            db.execute(f"UPDATE digues_reperes SET {assignments},revision_validation=revision_validation+1 "
                       "WHERE id=:id",dict(values,id=repere))
    return repere or digue


def digue_supprimer(db, digue, repere, revision, modification):
    with transaction(db):
        _check_digue(db,digue,repere,revision,modification)
        db.execute("DELETE FROM digues_reperes WHERE id=?", (repere,))
        db.execute("DELETE FROM digues WHERE id=?", (digue,))


def preview_reference(db, course, start, end):
    return db.execute("""SELECT AsWKT(ST_Line_Substring(ligne,?,?),17),signature
                        FROM _axes WHERE id=? AND admissible""",
                      (start,end,course)).fetchone()


def section_supprimer(db, identifier, revision):
    with transaction(db):
        cursor = db.execute("DELETE FROM ah_sections WHERE id=? AND revision_validation=?",
                            (identifier, revision))
        if cursor.rowcount != 1:
            raise Conflit("La section a changé. Actualisez avant de la supprimer.")


def sections_candidates(db, ah_id, *, display=False):
    geom = "ST_Line_Substring(ligne,min(a,b),max(a,b))"
    projection = f"ST_Length({geom}),signature,AsWKT({geom},17)" if display else f"{geom},signature"
    return db.execute(f"""WITH RECURSIVE intersections AS MATERIALIZED (
        SELECT a.id,a.ligne,a.signature,ST_LineMerge(ST_UnaryUnion(
            ST_CollectionExtract(ST_Intersection(s.geom,a.ligne),2))) AS morceaux
        FROM _axes a JOIN ah_stockage s ON ST_Intersects(s.geom,a.geom)=1
        WHERE s.ah_id=? AND a.admissible
    ), parties(id,ligne,signature,morceaux,n) AS (
        SELECT id,ligne,signature,morceaux,1 FROM intersections WHERE ST_NumGeometries(morceaux)>0
        UNION ALL SELECT id,ligne,signature,morceaux,n+1 FROM parties WHERE n<ST_NumGeometries(morceaux)
    ), fractions AS (
        SELECT *, ST_Line_Locate_Point(ligne,ST_StartPoint(partie)) AS a,
                  ST_Line_Locate_Point(ligne,ST_EndPoint(partie)) AS b
        FROM (SELECT *,ST_GeometryN(morceaux,n) AS partie FROM parties)
    )
    SELECT id,min(a,b),max(a,b),{projection}
    FROM fractions WHERE a<>b AND ST_Equals(ST_Line_Substring(ligne,min(a,b),max(a,b)),partie)=1
    ORDER BY 1,2,3""",(ah_id,)).fetchall()
