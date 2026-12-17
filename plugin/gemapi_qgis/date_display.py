"""Présentation des dates et des instants ISO, sans agir sur leur stockage."""

from datetime import date, datetime


DATE_FORMAT = "dd/MM/yyyy"
TIMESTAMP_FORMAT = "dd/MM/yyyy à HH:mm"


def display_date(value):
    if not value:
        return None
    try:
        return date.fromisoformat(value).strftime("%d/%m/%Y")
    except ValueError:
        return value


def display_timestamp(value):
    if not value:
        return None
    if len(value) == 10:
        return display_date(value)
    try:
        instant = datetime.fromisoformat(value)
    except ValueError:
        return value
    return instant.astimezone().strftime("%d/%m/%Y à %H:%M")


def timestamp_expression(field):
    # Le retour depuis l’époque Unix utilise le fuseau local du client QGIS.
    return f"""format_date(datetime_from_epoch(epoch(to_datetime("{field}"))), '{TIMESTAMP_FORMAT}')"""
