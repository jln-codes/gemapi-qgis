"""Présentation des longueurs : aucun arrondi des valeurs métier."""
from decimal import Decimal, ROUND_HALF_UP


# Les valeurs exactement à mi-distance sont arrondies en s'éloignant de zéro.
def format_length(value):
    if value is None:
        return '—'
    rounded = Decimal(str(value)).to_integral_value(rounding=ROUND_HALF_UP)
    return f'{int(rounded):,}'.replace(',', ' ')


def length_expression(field):
    return f'''format_number(round({field},0),0,'fr')'''


def sql_length(field):
    return f"replace(printf('%,d',CAST(round({field}) AS INTEGER)),',',' ')"


# Uniquement pour les champs calculés ou les couches en lecture seule. Le
# widget Range présenté en édition normaliserait la valeur de son éditeur.
LENGTH_WIDGET = {'Precision': 0, 'AllowNull': True, 'Min': 0.,
                 'Max': 1e18, 'Step': 1., 'Style': 'SpinBox'}


def length_fields(table):
    if table in ('digues', 'ah_sections'):
        return ('longueur_m_numerique',)
    if table == 'qgis_troncons_virtuels_carte':
        return ('debut_m', 'fin_m', 'longueur_m_numerique')
    if table == 'qgis_prestations_fiches' or table.startswith('qgis_prestations_carte_'):
        return ('longueur_m',)
    return ()


def trunk_expression():
    return ('''coalesce(nullif(trim("designation"),''),concat('Tronçon ','''
            + length_expression('"debut_m"') + ",' – '," + length_expression('"fin_m"') + ",' m'))")
