"""Renderer display helpers."""

import c4d


def detect_renderer_name(render_data):
    if render_data is None or not hasattr(c4d, "RDATA_RENDERENGINE"):
        return "Unknown"

    try:
        engine = render_data[c4d.RDATA_RENDERENGINE]
    except Exception:
        return "Unknown"

    if _matches_named_constant(engine, ("REDSHIFT",)):
        return "Redshift"
    if _matches_named_constant(engine, ("PHYSICAL",)):
        return "Physical"
    if _matches_named_constant(engine, ("STANDARD",)):
        return "Standard"
    return "Unknown"


def _matches_named_constant(value, tokens):
    for name in dir(c4d):
        upper_name = name.upper()
        if not all(token in upper_name for token in tokens):
            continue
        if "RDATA" not in upper_name and "RENDERENGINE" not in upper_name:
            continue
        constant_value = getattr(c4d, name)
        if isinstance(constant_value, int) and constant_value == value:
            return True
    return False
