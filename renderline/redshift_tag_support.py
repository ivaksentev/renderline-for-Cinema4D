"""Redshift Object Tag support for Cinema 4D 2023+.

This module avoids numeric hardcoding. It uses public c4d symbols and runtime
description discovery.
"""

import re

import c4d

import tag_snapshot


PARAM_PRIMARY_VISIBLE = "primary_visible"
PARAM_SECONDARY_VISIBLE = "secondary_visible"
PARAM_VISIBILITY_OVERRIDE = "visibility_override"
PARAM_MATTE_OVERRIDE = "matte_override"
PARAM_MATTE_ENABLE = "matte_enable"
PARAM_MATTE_SHOW_BACKGROUND = "matte_show_background"
PARAM_MATTE_APPLY_SECONDARY = "matte_apply_secondary"
PARAM_MATTE_SHADOW_ENABLE = "matte_shadow_enable"
PARAM_MATTE_AFFECTS_ALPHA = "matte_affects_alpha"
PARAM_CASTS_SHADOWS = "casts_shadows"
PARAM_SELF_SHADOWS = "self_shadows"

_NAME_PATTERNS = {
    PARAM_PRIMARY_VISIBLE: (("primary", "ray", "visible"),),
    PARAM_SECONDARY_VISIBLE: (("secondary", "ray", "visible"),),
    PARAM_CASTS_SHADOWS: (("casts", "shadows"),),
    PARAM_SELF_SHADOWS: (("self", "shadows"),),
    PARAM_MATTE_ENABLE: (("matte", "enable"), ("enable", "matte")),
    PARAM_MATTE_SHOW_BACKGROUND: (("show", "background"), ("background", "show")),
    PARAM_MATTE_APPLY_SECONDARY: (("apply", "secondary"), ("secondary", "rays")),
    PARAM_MATTE_SHADOW_ENABLE: (("shadow", "enable"), ("enable", "shadow")),
    PARAM_MATTE_AFFECTS_ALPHA: (("affects", "alpha"),),
}


def redshift_object_tag_available():
    return hasattr(c4d, "Trsobject")


def redshift_render_engine_active(doc):
    if doc is None or not redshift_object_tag_available():
        return False
    if not hasattr(c4d, "RDATA_RENDERENGINE"):
        return False

    render_data = doc.GetActiveRenderData()
    if render_data is None:
        return False

    try:
        active_engine = render_data[c4d.RDATA_RENDERENGINE]
    except Exception:
        return False

    redshift_values = []
    for name in dir(c4d):
        upper_name = name.upper()
        if "REDSHIFT" not in upper_name:
            continue
        if "RDATA" not in upper_name and "RENDERENGINE" not in upper_name:
            continue
        value = getattr(c4d, name)
        if isinstance(value, int):
            redshift_values.append(value)

    return active_engine in redshift_values


def find_or_create_redshift_tag(obj):
    if obj is None or not redshift_object_tag_available():
        return None, False

    tag = obj.GetTag(c4d.Trsobject)
    if tag is not None:
        return tag, False
    tag = obj.MakeTag(c4d.Trsobject)
    return tag, True


def discover_parameters(tag):
    result = {}
    if tag is None:
        return result

    try:
        description = tag.GetDescription(c4d.DESCFLAGS_DESC_NONE)
    except Exception:
        return result

    group_names = {}
    entries = []
    for bc, desc_id, group_id in description:
        name = _read_description_name(bc)
        if not name:
            continue
        entries.append((name, desc_id, group_id))
        group_names[_desc_key(desc_id)] = _normalize_name(name)

    current_section = ""
    for name, desc_id, group_id in entries:
        normalized_name = _normalize_name(name)
        normalized_group = group_names.get(_desc_key(group_id), "")
        if "visibility" in normalized_name:
            current_section = "visibility"
        elif "matte" in normalized_name:
            current_section = "matte"
        elif normalized_name == "shadow":
            current_section = "shadow"

        if normalized_name == "override":
            if (current_section == "visibility" or "visibility" in normalized_group) and PARAM_VISIBILITY_OVERRIDE not in result:
                result[PARAM_VISIBILITY_OVERRIDE] = desc_id
            if (current_section == "matte" or "matte" in normalized_group) and PARAM_MATTE_OVERRIDE not in result:
                result[PARAM_MATTE_OVERRIDE] = desc_id
            continue
        if normalized_name in ("enable", "enabled"):
            if current_section == "matte" and PARAM_MATTE_ENABLE not in result:
                result[PARAM_MATTE_ENABLE] = desc_id
            elif current_section == "shadow" and PARAM_MATTE_SHADOW_ENABLE not in result:
                result[PARAM_MATTE_SHADOW_ENABLE] = desc_id
            continue
        for param_key, patterns in _NAME_PATTERNS.items():
            if param_key in result:
                continue
            if _matches_any_pattern(normalized_name, patterns):
                result[param_key] = desc_id
    return result


def environment_parameters_available(root, messages):
    tag, created = find_or_create_redshift_tag(root)
    if tag is None:
        messages.append("Redshift Object Tag is not available for Environment Root.")
        return False

    params = discover_parameters(tag)
    if created:
        root.KillTag(c4d.Trsobject)

    required = (PARAM_VISIBILITY_OVERRIDE, PARAM_PRIMARY_VISIBLE, PARAM_SECONDARY_VISIBLE)
    missing = [key for key in required if key not in params]
    if missing:
        messages.append("Redshift Object Tag required parameters not found: %s" % ", ".join(missing))
        return False
    return True


def apply_environment_product_pass(root, messages, log_usage=False):
    snapshot = tag_snapshot.TagOverrideSnapshot()
    if root is None:
        return snapshot

    used_params = set()
    tag, created = find_or_create_redshift_tag(root)
    if tag is None:
        messages.append("Redshift Object Tag is not available for: %s" % _object_name(root))
        return snapshot
    messages.append("%s Redshift Object Tag for Environment Root subtree: %s" % (
        "Created temporary" if created else "Modified existing",
        _object_name(root),
    ))

    params = discover_parameters(tag)
    required = (PARAM_VISIBILITY_OVERRIDE, PARAM_PRIMARY_VISIBLE, PARAM_SECONDARY_VISIBLE)
    missing = [key for key in required if key not in params]
    if missing:
        if created:
            root.KillTag(c4d.Trsobject)
        messages.append("Redshift Object Tag parameters not found on %s: %s" % (
            _object_name(root),
            ", ".join(missing),
        ))
        return snapshot

    changes = [
        (params[PARAM_VISIBILITY_OVERRIDE], True),
        (params[PARAM_PRIMARY_VISIBLE], False),
        (params[PARAM_SECONDARY_VISIBLE], True),
    ]
    used_params.update(required)
    _append_optional_visibility_change(
        changes,
        used_params,
        params,
        PARAM_CASTS_SHADOWS,
        False,
        messages,
        "Environment Root",
    )
    _append_optional_visibility_change(
        changes,
        used_params,
        params,
        PARAM_SELF_SHADOWS,
        False,
        messages,
        "Environment Root",
    )
    _snapshot_and_apply(snapshot, root, tag, created, changes)
    if log_usage and used_params:
        messages.append("Redshift Environment parameters resolved on root subtree: %s" % ", ".join(sorted(used_params)))
    return snapshot


def apply_catcher_matte(root, messages, log_usage=False):
    snapshot = tag_snapshot.TagOverrideSnapshot()
    if root is None:
        return snapshot

    used_params = set()
    tag, created = find_or_create_redshift_tag(root)
    if tag is None:
        messages.append("Redshift Object Tag is not available for: %s" % _object_name(root))
        return snapshot
    messages.append("%s Redshift Object Tag for Catcher Objects subtree: %s" % (
        "Created temporary" if created else "Modified existing",
        _object_name(root),
    ))

    params = discover_parameters(tag)
    required = (PARAM_MATTE_OVERRIDE, PARAM_MATTE_ENABLE, PARAM_MATTE_SHADOW_ENABLE)
    missing = [key for key in required if key not in params]
    if missing:
        if created:
            root.KillTag(c4d.Trsobject)
        messages.append("Redshift matte parameters were not found on %s: %s" % (
            _object_name(root),
            ", ".join(missing),
        ))
        return snapshot

    changes = [
        (params[PARAM_MATTE_OVERRIDE], True),
        (params[PARAM_MATTE_ENABLE], True),
        (params[PARAM_MATTE_SHADOW_ENABLE], True),
    ]
    used_params.update(required)
    if PARAM_VISIBILITY_OVERRIDE in params:
        changes.append((params[PARAM_VISIBILITY_OVERRIDE], True))
        used_params.add(PARAM_VISIBILITY_OVERRIDE)
    else:
        messages.append("Redshift Visibility Override parameter not found on Catcher Objects; shadow casting cannot be disabled safely.")
    _append_optional_visibility_change(
        changes,
        used_params,
        params,
        PARAM_CASTS_SHADOWS,
        False,
        messages,
        "Catcher Objects",
    )
    _append_optional_visibility_change(
        changes,
        used_params,
        params,
        PARAM_SELF_SHADOWS,
        False,
        messages,
        "Catcher Objects",
    )
    if PARAM_MATTE_SHOW_BACKGROUND in params:
        changes.append((params[PARAM_MATTE_SHOW_BACKGROUND], True))
        used_params.add(PARAM_MATTE_SHOW_BACKGROUND)
    if PARAM_MATTE_APPLY_SECONDARY in params:
        changes.append((params[PARAM_MATTE_APPLY_SECONDARY], True))
        used_params.add(PARAM_MATTE_APPLY_SECONDARY)
    if PARAM_MATTE_AFFECTS_ALPHA in params:
        changes.append((params[PARAM_MATTE_AFFECTS_ALPHA], True))
        used_params.add(PARAM_MATTE_AFFECTS_ALPHA)

    _snapshot_and_apply(snapshot, root, tag, created, changes)
    if log_usage and used_params:
        messages.append("Redshift Catcher parameters resolved on root subtree: %s" % ", ".join(sorted(used_params)))
    return snapshot


def _append_optional_visibility_change(changes, used_params, params, param_key, value, messages, label):
    if param_key in params:
        changes.append((params[param_key], value))
        used_params.add(param_key)
        messages.append("Redshift %s override: %s=%s" % (label, param_key, value))
        return True
    messages.append("Redshift %s parameter not found: %s" % (label, param_key))
    return False


def _snapshot_and_apply(snapshot, obj, tag, created, changes):
    old_values = []
    for desc_id, value in changes:
        old_values.append((desc_id, tag[desc_id]))
    snapshot.add(obj, c4d.Trsobject, tag, created, old_values)
    for desc_id, value in changes:
        tag[desc_id] = value


def _read_description_name(bc):
    try:
        return bc[c4d.DESC_NAME]
    except Exception:
        try:
            return bc.GetString(c4d.DESC_NAME, "")
        except Exception:
            return ""


def _normalize_name(name):
    return re.sub(r"[^a-z0-9]+", " ", str(name).lower()).strip()


def _matches_any_pattern(normalized_name, patterns):
    for pattern in patterns:
        if all(token in normalized_name for token in pattern):
            return True
    return False


def _desc_key(desc_id):
    return str(desc_id)


def _object_name(obj):
    if obj is None:
        return "<missing>"
    return obj.GetName() or "<unnamed>"
