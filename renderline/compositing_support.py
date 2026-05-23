"""Standard/Physical Compositing Tag support."""

import c4d

import tag_snapshot


COMPOSITING_SECONDARY_PARAMS = (
    "COMPOSITINGTAG_SEENBYRAYS",
    "COMPOSITINGTAG_SEENBYTRANSPARENCY",
    "COMPOSITINGTAG_SEENBYREFRACTION",
    "COMPOSITINGTAG_SEENBYREFLECTION",
)

ENVIRONMENT_PRODUCT_SHADOW_PARAMS = {
    "COMPOSITINGTAG_CASTSHADOW": False,
    "COMPOSITINGTAG_RECEIVESHADOW": False,
    "COMPOSITINGTAG_SEENBYCAMERA": False,
    "COMPOSITINGTAG_SEENBYRAYS": False,
    "COMPOSITINGTAG_SEENBYGI": False,
    "COMPOSITINGTAG_SEENBYTRANSPARENCY": False,
    "COMPOSITINGTAG_SEENBYREFRACTION": False,
    "COMPOSITINGTAG_SEENBYREFLECTION": False,
    "COMPOSITINGTAG_SEENBYAO": False,
    "COMPOSITINGTAG_BACKGROUND": False,
    "COMPOSITINGTAG_BACKGROUND_GI": False,
}


def iter_subtree(root):
    if root is None:
        return
    yield root
    child = root.GetDown()
    while child is not None:
        for node in iter_subtree(child):
            yield node
        child = child.GetNext()


def is_available():
    return hasattr(c4d, "Tcompositing") and hasattr(c4d, "COMPOSITINGTAG_SEENBYCAMERA")


def apply_environment_product_pass(root, keep_secondary, messages):
    snapshot = tag_snapshot.TagOverrideSnapshot()
    if root is None:
        return snapshot
    if not is_available():
        messages.append("Compositing Tag parameters are not available in this Cinema 4D runtime.")
        return snapshot

    messages.append("Standard/Physical Environment Root override: %s" % _object_name(root))
    params = dict(ENVIRONMENT_PRODUCT_SHADOW_PARAMS)

    _apply_params(root, params, snapshot, messages, include_subtree=False)
    return snapshot


def apply_catcher_matte(root, messages):
    snapshot = tag_snapshot.TagOverrideSnapshot()
    if root is None:
        return snapshot
    if not is_available() or not hasattr(c4d, "COMPOSITINGTAG_BACKGROUND"):
        messages.append("Compositing Tag background parameter is not available in this Cinema 4D runtime.")
        return snapshot

    params = {
        "COMPOSITINGTAG_BACKGROUND": True,
    }
    if hasattr(c4d, "COMPOSITINGTAG_RECEIVESHADOW"):
        params["COMPOSITINGTAG_RECEIVESHADOW"] = True
    if hasattr(c4d, "COMPOSITINGTAG_BACKGROUND_GI"):
        params["COMPOSITINGTAG_BACKGROUND_GI"] = True
    if hasattr(c4d, "COMPOSITINGTAG_MATTEOBJECT"):
        params["COMPOSITINGTAG_MATTEOBJECT"] = True

    _apply_params(root, params, snapshot, messages)
    return snapshot


def _apply_params(root, named_params, snapshot, messages, include_subtree=True):
    objects = iter_subtree(root) if include_subtree else (root,)
    for obj in objects:
        tag = obj.GetTag(c4d.Tcompositing)
        created = False
        if tag is None:
            tag = obj.MakeTag(c4d.Tcompositing)
            created = True
        if tag is None:
            messages.append("Failed to create Compositing Tag for: %s" % (obj.GetName() or "<unnamed>"))
            continue
        messages.append("%s Compositing Tag for: %s" % (
            "Created temporary" if created else "Modified existing",
            obj.GetName() or "<unnamed>",
        ))

        old_values = {}
        resolved_params = {}
        for param_name, value in named_params.items():
            if not hasattr(c4d, param_name):
                messages.append("Compositing parameter is unavailable: %s" % param_name)
                continue
            param_id = getattr(c4d, param_name)
            old_values[param_id] = tag[param_id]
            resolved_params[param_id] = value
            messages.append("  %s = %s on %s" % (param_name, value, obj.GetName() or "<unnamed>"))

        snapshot.add(obj, c4d.Tcompositing, tag, created, old_values)
        for param_id, value in resolved_params.items():
            tag[param_id] = value


def _object_name(obj):
    if obj is None:
        return "<missing>"
    return obj.GetName() or "<unnamed>"
