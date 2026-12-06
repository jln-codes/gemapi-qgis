"""Comparer le dictionnaire, les rôles FK et le relationnel de la conception 08B."""
from collections import Counter
from pathlib import Path
import re


DOSSIER = Path(__file__).resolve().parent / "lot08"


def lire(nom):
    return (DOSSIER / nom).read_text(encoding="utf-8")


def verifier():
    colonnes = set()
    for nom, section in re.findall(
        r"^## (\w+)\n(.*?)(?=^## |\Z)", lire("inventaire.md"), re.M | re.S
    ):
        for champ in re.findall(r"^\| `(\w+)` \|", section, re.M):
            colonnes.add((nom, champ))
    relationnel = lire("08-relationnel.mmd")
    dessinees = set()
    for nom, bloc in re.findall(r"^    (\w+) \{\n(.*?)^    \}", relationnel, re.M | re.S):
        for champ in re.findall(r"^        \w+ (\w+)", bloc, re.M):
            dessinees.add((nom, champ))
    assert len({table for table, champ in colonnes}) == 49
    assert len(colonnes) == 454 and colonnes == dessinees, "Colonnes du diagramme"

    roles = Counter()
    for enfant, champ, parent, cle in re.findall(
        r"^\| `(\w+)\.(\w+)` \| `(\w+)\.(\w+)`", lire("relations.md"), re.M
    ):
        assert (enfant, champ) in colonnes and (parent, cle) in colonnes
        roles[parent, enfant, champ] += 1
    fleches = Counter(re.findall(r'^    (\w+) [|.{}o-]+ (\w+) : "(\w+)"$', relationnel, re.M))
    assert len(roles) == 112 and roles == fleches, "Rôles de clés étrangères"

    correspondances = re.findall(r"^\| `(\w+\.\w+)` \|", lire("correspondances.md"), re.M)
    assert len(correspondances) == len(set(correspondances)) == 453
    print("49 tables, 454 colonnes, 112 rôles FK et 453 colonnes sources vérifiés.")


if __name__ == "__main__":
    verifier()
