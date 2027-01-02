"""Construire les deux candidats puis remplacer dist/ après les deux qualifications."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
from tempfile import mkdtemp

ROOT = Path(__file__).resolve().parents[1]
EDITIONS = ("gemapi", "seah-suivi")
PHASES = ("reference", "desktop", "graphique", "terrain", "reinstallation")


def run(directory, log, command, revision):
    print(directory.name, log, flush=True)
    env = dict(os.environ, GEMAPI_SOURCE_REVISION=revision, GEMAPI_CONSTRUCTION_PROOFS=str(log.parent),
               QT_QPA_PLATFORM="offscreen",
               QGIS_PREFIX_PATH="/usr", PYTHONDONTWRITEBYTECODE="1",
               PYTHONPATH=os.pathsep.join(map(str, (directory, directory / "plugin"))))
    with log.open("xb") as stream:
        result = subprocess.run(command, cwd=directory, env=env, stdout=stream, stderr=subprocess.STDOUT)
    if result.returncode:
        print(log.read_text(errors="replace")[-2400:], file=sys.stderr)
        result.check_returncode()


def verify_coexistence(work, revision):
    root = work / "coexistence"
    run(ROOT, work / "coexistence.log",
        [sys.executable, "plugin/tests/qualifier_coexistence_01.py", str(work / "dist"), str(root)], revision)
    for first in EDITIONS:
        evidence = json.loads((root / (first + "-en-premier") / "resultat.json").read_text())
        if evidence["ordre"][0] != first:
            raise ValueError("Ordre d’installation incorrect dans la preuve de coexistence")
        if set(evidence["installation"]["ergonomie"]) != set(EDITIONS):
            raise ValueError("Recette ergonomique des deux éditions incomplète")
        for edition, digest in evidence["installation"]["archives"].items():
            lot = work / "dist" / edition
            installed, = lot.glob(f"{edition}-qgis-*.zip")
            if digest != sha256(installed.read_bytes()).hexdigest():
                raise ValueError("La coexistence a été éprouvée avec d’autres ZIP")


def report(edition, evidence, lot, revision):
    projects = json.loads((evidence / "projets/resultat.json").read_text())
    perennite = json.loads((evidence / "perennite/resultat.json").read_text())
    if not all(perennite[key] for key in ("annulation", "rejeu", "projet_derive", "creation", "sauvegarde",
                                          "retour_arriere", "atlas", "quatre_fonds", "maitre_personnalise",
                                          "refus_edition", "refus_brouillon", "modification_concurrente")):
        raise ValueError("Recette des projets personnalisés incomplète")
    desktop = json.loads((evidence / "recette-desktop/qualification.json").read_text())
    galleries = json.loads((evidence / "galeries/resultat.json").read_text())
    disorders = json.loads((evidence / "desordres-cartographiques/resultat.json").read_text())
    consolidation = json.loads((evidence / "consolidation-02/resultat.json").read_text())
    if not all(consolidation.get(key) for key in ('fiche_masquee', 'collages', 'emprise_prestation')):
        raise ValueError("Recette de consolidation 0.9.68 incomplète")
    if (disorders["dimensions"] != ["points", "lignes", "polygones"] or not disorders["repli"]
            or not disorders["observation_desordre_vegetation"] or not disorders["cycle_fenetres"]):
        raise ValueError("Recette des fiches cartographiques incomplète")
    if not all(galleries[key] for key in ('rattachement_direct', 'reclassement_direct',
                                         'selecteur_volumineux', 'edition_photo_contextuelle')):
        raise ValueError("Recette du rattachement et du reclassement depuis les fiches incomplète")
    if not all(galleries[key] for key in ('changement_dimension', 'suivi_aller_retour')):
        raise ValueError("Recette du changement de dimension et des conversions de suivi incomplète")
    if not galleries["cycle_de_vie"]:
        raise ValueError("Recette des opérations descendantes incomplète")
    if not galleries["creations_contextuelles"]:
        raise ValueError("Recette des créations contextuelles incomplète")
    maps = json.loads((evidence / "cartographie/resultat.json").read_text())
    native_maps = json.loads((evidence / "cartographie-native/resultat.json").read_text())
    pdf = json.loads((evidence / "rapports-02/resultat.json").read_text())
    if pdf["associations"] != [0, 1, 20, 300]:
        raise ValueError("Recette des listes d’associations incomplète")
    reload = json.loads((evidence / "rechargement/resultat.json").read_text())
    codes = {2154, *range(3942, 3951)}
    records = projects["projets"]
    if {r["epsg"] for r in records if r["ouverture"] and r["réouverture"]} != codes:
        raise ValueError("Matrice de projets incomplète")
    terrain = (evidence / "terrain.log").read_text()
    if any(f"EPSG:{code} · retour validé" not in terrain for code in codes):
        raise ValueError("Retours terrain incomplets")
    if not all(marker in terrain for marker in ('Terrain 16 · commande atomique', 'Terrain 16 · hydrographie intégrale',
                                                'Concurrence · deux digues', 'Reclassement · reprise confirmée',
                                                'Héritages · dessins facultatifs')):
        raise ValueError("Contrôles des retours concurrents incomplets")
    plugin, = lot.glob(f"{edition}-qgis-*.zip")
    digest = sha256(plugin.read_bytes()).hexdigest()
    if consolidation['archive_sha256'] != digest:
        raise ValueError("Les contrôles de consolidation portent sur une autre extension")
    if reload["sha256_apres"] != digest:
        raise ValueError("La réinstallation porte sur une autre extension")
    if not reload.get("logo_profil_sha256"):
        raise ValueError("Le logo personnalisé n’a pas été vérifié après réinstallation et redémarrage")
    sqlite, spatialite, geos = desktop["moteurs"]
    full = edition == "gemapi"
    identity = "GEMAPI-QGIS" if full else "SEAH-Suivi"
    scope = ("Assistant et voix testés avec services simulés. Milieux naturels et bassin hydrographique conservés."
             if full else "Contrôle récursif des ZIP, QGZ et TAR.XZ réussi. Aucun module conversationnel ou vocal, aucune commande dédiée ni référence aux familles exclues dans les fichiers contrôlés. "
             "La démonstration emploie cinq stockages fictifs supplémentaires.")
    fonts = (" Le téléchargement de la police Open Sans a échoué pendant la réinstallation."
             if "Open Sans a échoué" in str(reload) else "")
    assistant_draft = " Le brouillon de l’assistant a été contrôlé dans GEMAPI-QGIS." if full else ""
    text = f"""# {identity} · candidat 926

Révision `{revision}`. Linux, QGIS {projects["qgis"]}, Python {platform.python_version()}, SQLite {sqlite}, SpatiaLite {spatialite}, GEOS {geos}. La version de l’extension et les empreintes des fichiers figurent dans `manifeste-926.sha256`.

## Tests automatisés réussis

- Les modes géométriques propres et hérités, les unions mixtes et la fermeture transactionnelle ont été exercés dans les dix SCR. Les désordres et observations à dessin facultatif conservent leur identité. La longueur des digues est calculée sur le tracé.
- Dates civiles de 0001 à 9999, contrôle des 25 caractères Unicode White_Space, instants UTC à la microseconde, refus et conservation des valeurs sur insertions et mises à jour SQL.
- Modèle 926 à {53 if full else 51} tables, 22 nomenclatures et 325 entrées, transactions et annulations. Partition des digues, partage à parts égales, urgence des observations et réseaux et équipements dans les trois dimensions.
- Reconstruction de Montagny, 100 prestations, 123 copies JPEG indépendantes et 20 références volontairement absentes. PDF détaillé de {desktop['pdf_detail_pages']} pages sur échantillon avec « Photographie indisponible » et synthèse contrôlée. La mission complète contient 143 fiches photo et 123 fichiers, la sélective 8 fiches et 5 fichiers.
- Commande composite et refus atomique, couches privées, réouverture, correction géométrique native via OGR, retour des collections mixtes, microsecondes et NULL vérifiés.
- Format 16 identifié, missions complètes et sélectives, refus croisés, géométries propres et héritages dynamiques, liens hors périmètre, compensation des médias et rejeu sans doublon. Retours vérifiés en EPSG 2154 et 3942 à 3950.
- Réseau hydrographique intégral vérifié dans chaque mode, comparaison des identités et géométries avec la source, contrôle du catalogue et des suivis hors périmètre. Création, modification et suppression admissibles de digues, contrôles des dépendances, des bornes et des héritages, conservation de l’identité et rejeu. Les essais utilisent le fournisseur OGR.
- Validation des créations au bureau par défaut, choix explicite, conservation des valeurs lors des corrections, y compris NULL, et conservation des règles terrain. Les commandes de gestion des tronçons et de modification du tracé sont distinctes. Les tests comparent la géométrie binaire avant et après segmentation et vérifient les destinations neutres du reclassement.
- Observations patrimoniales avec ou sans dessin, identification et rendu des trois dimensions, ajout, modification, retrait et rejeu. Contrôles de chronologie sur les observations, les désordres et les {15 if full else 14} familles patrimoniales à début obligatoire. Construction à neuf au modèle 926 et missions au format 16.
- Deux missions sur deux digues, conservation des saisies indépendantes, conflits sur modification, suppression, transfert et reclassement. Photo sur observation conservée, confirmation de la reprise d’une observation compatible et de sa photo, refus d’une urgence incompatible et d’un lien vers l’ancienne famille. Bilan revérifié sous transaction et rejeu sans doublon.
- Contrôle dans les projets livrés de l’option OGR qui maintient les verrous SQLite en lecture. Les essais dans l’application QField réelle sont distincts de cette CI.
- Logo générique et logo personnalisé. Réinstallation et relecture dans un nouveau processus QGIS. Rendus des cinq modèles avec cinq formats de logo, contrôle des fiches de désordres et des listes de 0, 1, 20 et 300 associations, avec comparaison du texte extrait. {sum(pdf['pages'].values())} pages de la matrice des logos ont été rendues sous Linux.
- La charte a été contrôlée sur {len(maps['desktop'])} couches classées dans la démonstration Desktop, {len(maps['terrain-complet'])} dans la mission complète et {len(maps['terrain-selectif'])} dans la mission sélective. Ordre de légende et de rendu, géométries, couleurs, contours et visibilité de l’OSM vérifiés sous Linux. Les résultats du moteur d’étiquetage ont été comparés aux désignations sur un, deux puis six tronçons, avec zoom sur le deuxième, réouverture et modification du découpage. Les preuves graphiques sont conservées sous `audits/`.
- {scope}
- Refus des formats 6 à 15, du ZIP de format 16 dépourvu de la colonne d’identification et des missions complète et sélective de l’autre édition. Les cinq ressources canoniques du constructeur ont été contrôlées.

## Parcours graphiques automatisés réussis

QGIS Desktop en profil vierge, création et réouverture des dix projets, démonstration déplacée avec {desktop['couches']} couches locales, formulaires, référentiels et réinstallation de l’extension en session. Le contour administratif et la configuration OpenStreetMap sont vérifiés hors ligne.{fonts}

Reclassement individuel, réouverture de la galerie cible et conservation de sa photographie. Galeries natives de {len(galleries['familles'])} familles, observations et prestations. Galerie de {galleries['references']} références avec pagination SQL, changement d’entité, accès à l’observation et à la photographie, visionneuse, fichiers indisponibles, actualisation et table attributaire en mode formulaire.

Fiches des désordres sur les trois dimensions : identification cartographique, table attributaire, historique, galerie, rattachement, lecture seule et repli du widget vérifiés sous QGIS Desktop. Depuis la galerie native, choix cartographique de la végétation, confirmation de la remise de l’urgence à Indéfini, aller-retour et annulation vérifiés. UUID, données métier et photographie conservés. Le sélecteur d’origine est qualifié sur 402 désordres, avec homonymes et tri numérique. La fiche native d’une photographie ouvre sa correction par UUID et affiche les métadonnées enregistrées.

Consolidation 0.9.68 sous QGIS Desktop. {consolidation['fiche_masquee']}. Collages natifs {consolidation['collages'].lower()}. {consolidation['emprise_prestation']}.

Cycle des fenêtres : masquage et restauration, retour du brouillon au premier plan, annulation et erreur de sélection cartographique, passage entre les prestations, le suivi et les rapports, ouverture après enregistrement et fermeture de projet. La révocation du contexte conserve les saisies utiles en consultation, avec fermeture des connexions SQLite.{assistant_draft}

Mises en page natives A3 : {native_maps["demo"]} cartes initiales dans Montagny. Rendus, légendes filtrées, création groupée, emprises modifiées, transfert, suppression, désordres hérités, copie personnelle et restauration vérifiés dans QGIS Desktop.

Avertissement harmonisé sur session d’édition incompatible, conservation du tampon et relance après annulation explicite, filiation intégrale du signalement et confirmation du rattachement vérifiés dans les deux éditions. Disponibilité contextuelle du logo et persistance séparée vérifiées en coexistence.

Coexistence des deux extensions unifiées testée dans un même profil vierge pour chaque ordre d’installation. Une icône de lancement par édition et sept commandes sans icône dont deux commandes terrain dans le sous-menu de chaque extension. Passage d’une démonstration à l’autre et retour à un projet QGIS ordinaire. Les formulaires, la traçabilité, les logos distincts dans les PDF, les missions des deux éditions, les refus croisés, les réinstallations et désinstallations indépendantes et le redémarrage ont été vérifiés.

Le maître standard est créé depuis la base ou régénéré au même emplacement. Le remplacement d’un maître personnalisé conserve sa sauvegarde intégrale. Annulation, refus d’une édition ou d’un brouillon, détection d’une modification concurrente et restauration automatique après échec de réouverture vérifiés. Les trois fonds IGN et OpenStreetMap sont valides dans QGIS. OpenStreetMap est décoché par défaut.

Le dérivé personnalisé retrouve ses {perennite["couches"]} couches, ses {perennite["relations"]} relations et sa référence à Digues dans l’atlas après remplacement du maître. Le PDF de l’atlas, les photographies, la consultation du patrimoine, l’édition des couches personnelles et le retour d’une mission avec raster du dérivé ont été vérifiés.

## Recette humaine en attente

Valider sur poste et appareil QField, notamment les gestes de collecte et la prise de photos. Les essais Windows, Android sur appareil et audio matériel demandent leur propre qualification. Conserver la réserve SQLite 3.53.4. La publication définitive attend la recette humaine.
"""
    path = lot / "QUALIFICATION.md"
    path.write_text(text)
    with (lot / "manifeste-926.sha256").open("a", encoding="ascii") as output:
        print(sha256(path.read_bytes()).hexdigest(), path.name, sep="  ", file=output)


def qualify(edition, work, revision):
    lot = work / "dist" / edition
    evidence = work / edition
    evidence.mkdir()
    tree = ROOT if edition == "gemapi" else work / "sources"
    cmd = [sys.executable, "plugin/tools/build_plugin.py", "--edition", edition,
           "--distribution", str(lot), "--revision", revision]
    if tree != ROOT:
        cmd.extend(["--sources", str(tree)])
    run(ROOT, evidence / "construction.log", cmd, revision)
    for phase in PHASES:
        run(tree, evidence / (phase + ".log"),
            ["bash", "scripts/qualifier_distribution.sh", str(lot), str(evidence), phase], revision)


def verify_lot(edition, work, revision):
    lot = work / "dist" / edition
    evidence = work / edition
    tree = ROOT if edition == "gemapi" else work / "sources"
    other, = (name for name in EDITIONS if name != edition)
    report(edition, evidence, lot, revision)
    run(tree, evidence / "verification.log", [sys.executable, "tests/model/verifier_distribution.py",
                                             str(lot), "--revision", revision,
                                             "--missions", str(evidence / "missions"),
                                             "--missions-autre-edition", str(work / other / "missions")], revision)
    run(tree, evidence / "public.log", [sys.executable, "scripts/check_public_content.py", str(lot)], revision)


def main():
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT):
        sys.exit("Construire depuis une révision propre.")
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    (ROOT / "audits").mkdir(exist_ok=True)
    work = Path(mkdtemp(prefix="qualification-", dir=ROOT / "audits"))
    print(work, flush=True)
    with ThreadPoolExecutor(max_workers=2) as pool:
        tasks = [pool.submit(qualify, edition, work, revision) for edition in EDITIONS]
        for task in tasks:
            task.result()
        verify_coexistence(work, revision)
        checks = [pool.submit(verify_lot, edition, work, revision) for edition in EDITIONS]
        for check in checks:
            check.result()
    current = ROOT / "dist"
    previous = work / "precedent"
    if current.exists():
        current.rename(previous)
    try:
        (work / "dist").rename(current)
    except OSError:
        if previous.exists():
            previous.rename(current)
        raise


if __name__ == "__main__":
    main()
