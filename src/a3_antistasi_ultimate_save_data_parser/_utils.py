from msgspec import NODEFAULT, Struct, structs


def required_fields(type_: type[Struct]) -> set[str]:
    """Return names of required fields for `Struct` classes in this package."""
    derived_fields = getattr(type_, "__DERIVED_FIELDS__", ())
    return {
        field.name
        for field in structs.fields(type_)
        if field.name not in derived_fields and field.default is NODEFAULT
    }
