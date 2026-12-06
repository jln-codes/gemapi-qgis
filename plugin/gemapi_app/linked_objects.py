"""Lecture du parent unique des trois familles d’objets liés (alias SQL o)."""
from .watercourse_labels import section_label_sql

PARENT_JOINS = """
LEFT JOIN sites_terrestres site ON site.id=o.site_terrestre_id
LEFT JOIN troncons troncon ON troncon.id=o.troncon_id
LEFT JOIN ah_ouvrage ouvrage ON ouvrage.id=o.ah_ouvrage_id
LEFT JOIN ah_stockage stockage ON stockage.id=o.ah_stockage_id
LEFT JOIN ah_sections section ON section.id=o.ah_section_id
LEFT JOIN cours_eau axe ON axe.id=section.cours_eau_id
LEFT JOIN ah amenagement ON amenagement.id=section.ah_id
"""
PARENT_KIND = """CASE WHEN site.id IS NOT NULL THEN 'site_terrestre'
WHEN troncon.id IS NOT NULL THEN 'troncons' WHEN ouvrage.id IS NOT NULL THEN 'ah_ouvrage'
WHEN stockage.id IS NOT NULL THEN 'ah_stockage' ELSE 'ah_sections' END"""
PARENT_ID = "coalesce(site.id,troncon.id,ouvrage.id,stockage.id,section.id)"
PARENT_NAME = f"""CASE WHEN site.id IS NOT NULL THEN site.nom
WHEN troncon.id IS NOT NULL THEN coalesce(troncon.designation,'Tronçon sans nom')
WHEN ouvrage.id IS NOT NULL THEN coalesce(ouvrage.nom,'Ouvrage AH sans nom')
WHEN stockage.id IS NOT NULL THEN stockage.nom
ELSE {section_label_sql('section', 'axe', 'amenagement')} END"""


def parent_query(table):
    """UUID enfant, type, UUID et nom du parent. Table issue du catalogue interne."""
    return f"SELECT o.id,{PARENT_KIND},{PARENT_ID},{PARENT_NAME} FROM {table} o {PARENT_JOINS}"
