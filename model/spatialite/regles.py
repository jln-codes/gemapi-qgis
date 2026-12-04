"""Installer les règles répétées à partir des clés et colonnes du DDL SpatiaLite."""

MEASURES = ("nombre_points", "longueur_m", "surface_m2", "type_geometrie",
            "type_geometrie_postgis", "possede_geometrie", "origine_mesures")
PARENTS = {"ah_stockage": "geom", "ah_ouvrage": "geom", "mobilier": "geometry",
           "cheminements": "geometry", "vegetation": "geometry"}
REFS = {"digues_reperes": ("riviere_id", "geom_riviere_signature"),
        "ah_sections": ("cours_eau_id", "geom_cours_eau_signature")}


def reject(condition, message):
    return f"SELECT RAISE(ABORT,'{message}') WHERE {condition};"


def trigger(db, name, event, table, body, when=""):
    db.execute(f"CREATE TRIGGER {name} {event} ON {table} "
               + (f"WHEN {when} " if when else "") + f"BEGIN\n{body}\nEND")


def guards(db, table):
    """Refuser REPLACE sur toutes les clés uniques et sur les alias rowid."""
    keys = [["rowid"]]
    required_defaults = [name for _, name, _, required, default, _, generated
                         in db.execute(f"PRAGMA table_xinfo({table})")
                         if required and default is not None and not generated]
    for _, index, unique, *_ in db.execute(f"PRAGMA index_list({table})"):
        if unique:
            keys.append([r[2] for r in db.execute(f'PRAGMA index_info("{index}")')])
    mode = reject("""NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0""",
                  "Connexion GEMAPI avec intégrité active requise")
    for event in ("INSERT", "UPDATE", "DELETE"):
        body = [mode]
        if event != "DELETE":
            # REPLACE substituerait autrement le défaut à un NULL explicite.
            if required_defaults:
                body.append(reject(" OR ".join(f"NEW.{c} IS NULL" for c in required_defaults),
                                   f"NULL explicite interdit sur {table}"))
            for key in keys:
                matches = " AND ".join(f"{c}=NEW.{c}" for c in key)
                other = " AND rowid<>OLD.rowid" if event == "UPDATE" else ""
                body.append(reject(f"EXISTS(SELECT 1 FROM {table} WHERE {matches}{other})",
                                   f"Collision interdite {table}.{key[0]}"))
        trigger(db, f"garde_{table}_{event}", f"BEFORE {event}", table, "\n".join(body))


def stamps(db, table, columns):
    if "date_modification" not in columns:
        return
    managed = {"modifie_par", "date_modification", "version", *MEASURES}
    fields = ",".join(c for c in columns if c not in managed)
    if "cree_le" in columns:
        trigger(db, f"creation_{table}", "BEFORE UPDATE OF cree_le", table,
                reject("NEW.cree_le IS NOT OLD.cree_le", "Date de création immuable"))
    now = "(SELECT instant FROM _ecriture)"
    # Comparaison lexicale sur les jetons UTC à six décimales produits par ce trigger.
    after = f"""CASE WHEN OLD.date_modification IS NULL OR {now}>OLD.date_modification THEN {now}
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END"""
    trigger(db, f"attribution_{table}", "BEFORE UPDATE OF modifie_par,date_modification", table,
            reject(f"NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR "
                   f"(NEW.date_modification IS NOT {now} AND NEW.date_modification IS NOT ({after}))",
                   "Horodatage ou auteur incorrect"))
    if "version" in columns:
        trigger(db, f"revision_{table}", "BEFORE UPDATE OF version", table,
                reject(f"NEW.version<>OLD.version+1 OR NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) "
                       f"OR NEW.date_modification IS NOT ({after})","Révision incohérente"))
    for event, operation, clock in (("INSERT", "INSERT", now),
                                    ("UPDATE", f"UPDATE OF {fields}", after)):
        version = ",version=OLD.version+1" if event == "UPDATE" and "version" in columns else ""
        trigger(db, f"auteur_{table}_{event}", f"AFTER {operation}", table,
                f"UPDATE {table} SET modifie_par=(SELECT auteur FROM _ecriture),date_modification={clock}{version} WHERE id=NEW.id;")


def snapshots(db, table, axis, signature):
    frozen = [axis, "debut_fraction", "fin_fraction", "geom_reference", signature]
    frozen += ["rive"] if table == "digues_reperes" else ["ah_id", "valide_par", "date_validation"]
    changed = " OR ".join(f"NEW.{c} IS NOT OLD.{c}" for c in frozen)
    validate = reject(f"""NOT EXISTS(SELECT 1 FROM _axes a WHERE a.id=NEW.{axis} AND a.admissible
          AND NEW.{signature}=a.signature AND AsBinary(NEW.geom_reference)=AsBinary(
          ST_Line_Substring(a.ligne,NEW.debut_fraction,NEW.fin_fraction)))""",
                      "Axe inadmissible ou instantané incorrect")
    if table == "ah_sections":
        validate += "\n" + reject("NEW.valide_par IS NOT (SELECT auteur FROM _ecriture) OR NEW.date_validation IS NOT (SELECT instant FROM _ecriture)",
                                    "Validateur ou date de validation incorrects")
    trigger(db, "premiere_"+table, "BEFORE INSERT", table,
            reject("NEW.revision_validation<>1", "Première révision attendue") + "\n" + validate)
    immutable = "NEW.id<>OLD.id" + (" OR NEW.digue_id<>OLD.digue_id" if table == "digues_reperes" else "")
    trigger(db, "figer_"+table, "BEFORE UPDATE", table,
            reject(immutable, "Identité immuable") + "\n" +
            reject(f"NEW.revision_validation=OLD.revision_validation AND ({changed})", "Référence figée") + "\n" +
            reject("NEW.revision_validation NOT IN (OLD.revision_validation, OLD.revision_validation+1)",
                   "Incrément de révision invalide"))
    trigger(db, "revalider_"+table, "BEFORE UPDATE", table, validate,
            "NEW.revision_validation<>OLD.revision_validation")


def rules(db, tables):
    for table in tables:
        guards(db, table)
        columns = [r[1] for r in db.execute(f"PRAGMA table_xinfo({table})") if not r[6]]
        stamps(db, table, columns)
    for table, (axis, signature) in REFS.items():
        snapshots(db, table, axis, signature)
    trigger(db, "orientation", "AFTER UPDATE OF geom", "cours_eau",
            "UPDATE cours_eau SET direction=NULL WHERE id=NEW.id;",
            "AsBinary(OLD.geom) IS NOT AsBinary(NEW.geom)")
    section_check = reject("""NEW.ah_section_id IS NOT NULL AND NOT EXISTS (
        SELECT 1 FROM ah_sections s JOIN _axes a ON a.id=s.cours_eau_id
        WHERE s.id=NEW.ah_section_id AND a.admissible AND s.geom_cours_eau_signature=a.signature
        AND ST_Equals(s.geom_reference,ST_Line_Substring(a.ligne,s.debut_fraction,s.fin_fraction))=1)""",
                           "Section AH à revalider")
    trigger(db, "section_prestation_insert", "BEFORE INSERT", "prestations", section_check)
    trigger(db, "section_prestation_update", "BEFORE UPDATE OF ah_section_id,geom", "prestations",
            section_check, "OLD.ah_section_id IS NOT NEW.ah_section_id OR OLD.geom IS NOT NEW.geom")
    fields = ",".join(MEASURES)
    update = f"""UPDATE prestations SET ({fields})=(SELECT {fields} FROM _mesures
                WHERE _mesures.id=prestations.id) WHERE """
    trigger(db, "mesures_coherentes", "BEFORE UPDATE OF "+fields, "prestations",
            reject("("+",".join("NEW."+c for c in MEASURES)+f") IS NOT (SELECT {fields} FROM _mesures "
                   "WHERE id=OLD.id)", "Les mesures sont calculées par la base"))
    trigger(db, "mesures_insert", "AFTER INSERT", "prestations", update+"id=NEW.id;")
    keys = ["ah_stockage_id","ah_ouvrage_id","mobilier_id","cheminement_id","vegetation_id"]
    trigger(db, "mesures_update", "AFTER UPDATE OF geom,"+",".join(keys), "prestations", update+"id=NEW.id;")
    for parent, key in zip(PARENTS, keys):
        geo = PARENTS[parent]
        trigger(db, "mesures_"+parent, "AFTER UPDATE OF "+geo, parent,
                update+f"geom IS NULL AND {key}=NEW.id;", f"OLD.{geo} IS NOT NEW.{geo}")
