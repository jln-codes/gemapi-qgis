"""Business watercourse names and Course (Patrimony) labels."""

def location_label(course, names=()):
    """Presentation only: retain the course label and deduplicate business names."""
    names = tuple(dict.fromkeys(name for value in names
                               if (name := text_name(value)) and name.strip()))
    return f"{course} ({', '.join(names)})" if names else course


def text_name(value):
    if value is None or (hasattr(value, 'isNull') and value.isNull()):
        return None
    return str(value)


def label_sql(alias):
    """The schema guarantees a nonblank business name; aliases are trusted."""
    return f"{alias}.designation"


def labels_query_sql(*, qualifications=False):
    qualification = (",(SELECT admissible FROM _axes WHERE id=c.id)"
                     if qualifications else "")
    return f"SELECT c.id,c.designation{qualification} FROM cours_eau c ORDER BY 2,1"


def section_label_sql(section="o", course="r", parent="a"):
    """Libellé autonome : AH et UUID court, sans référence hydrographique."""
    return f"coalesce(nullif(trim({section}.designation),''),{parent}.designation || ' — section ' || substr({section}.id,1,8))"


# Native field expression, with no identifier-based replacement.
QGIS_LABEL = '"designation"'
