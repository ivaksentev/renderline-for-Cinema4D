"""Standard/Physical Shadow Catcher Material support."""

import c4d


class ShadowCatcherMaterialSnapshot(object):
    def __init__(self, material=None, texture_tags=None, original_orders=None, messages=None):
        self.material = material
        self.texture_tags = texture_tags or []
        self.original_orders = original_orders or []
        self.messages = messages

    def debug_before_render(self):
        if self.messages is None:
            return
        self.messages.append("Shadow Catcher pre-render diagnostics:")
        self.messages.append("  material exists: %s" % (self.material is not None))
        if self.material is not None:
            self.messages.append("  material type: %s" % _type_label(self.material))
        for obj, tag in self.texture_tags:
            self.messages.append("  texture tag before RenderDocument: object=%s exists=%s attached=%s order=%s" % (
                _object_name(obj),
                tag is not None,
                _tag_is_attached(obj, tag),
                _format_texture_tag_order(obj),
            ))

    def restore(self):
        for obj, tag in reversed(self.texture_tags):
            if tag is None:
                continue
            if hasattr(tag, "Remove"):
                tag.Remove()
            elif self.messages is not None:
                self.messages.append("Temporary Shadow Catcher Material Tag could not be removed safely.")
        self.texture_tags = []

        if self.material is not None:
            if hasattr(self.material, "Remove"):
                self.material.Remove()
            elif self.messages is not None:
                self.messages.append("Temporary Shadow Catcher Material could not be removed safely.")
        self.material = None

        if self.messages is not None:
            for obj, original_order in self.original_orders:
                self.messages.append("Restored catcher material tag order for %s: before=%s after=%s" % (
                    _object_name(obj),
                    original_order,
                    _format_texture_tag_order(obj),
                ))
        self.original_orders = []


def iter_subtree(root):
    if root is None:
        return
    yield root
    child = root.GetDown()
    while child is not None:
        for node in iter_subtree(child):
            yield node
        child = child.GetNext()


def apply_shadow_catcher_material(doc, root, messages):
    snapshot = ShadowCatcherMaterialSnapshot(messages=messages)
    if doc is None or root is None:
        return snapshot
    if not _is_available():
        messages.append("Shadow Catcher Material is not available in this Cinema 4D runtime.")
        return snapshot

    material = c4d.BaseMaterial(c4d.Mshadowcatcher)
    if material is None:
        messages.append("Failed to create Shadow Catcher Material.")
        return snapshot
    material.SetName("Renderline Temporary Shadow Catcher")
    _configure_shadow_catcher_material(material)
    messages.append("Shadow Catcher Material created: type=%s" % _type_label(material))
    doc.InsertMaterial(material)
    messages.append("Shadow Catcher Material inserted into document.")
    snapshot.material = material
    messages.append("Created temporary Shadow Catcher Material for Catcher Objects: %s" % _object_name(root))

    receivers = _collect_receiver_objects(root, messages)
    if not receivers:
        messages.append("No catcher receiver geometry found under Catcher Objects: %s" % _object_name(root))
        return snapshot

    for obj in receivers:
        before_order = _format_texture_tag_order(obj)
        snapshot.original_orders.append((obj, before_order))
        messages.append("Catcher receiver selected: %s" % _object_name(obj))
        messages.append("  material tags before: %s" % before_order)
        tag = obj.MakeTag(c4d.Ttexture)
        if tag is None:
            messages.append("Failed to create temporary Material Tag for: %s" % _object_name(obj))
            continue
        messages.append("Created temporary Texture Tag on catcher receiver: %s" % _object_name(obj))
        _move_tag_to_end(obj, tag, messages)
        if not _set_tag_material(tag, material):
            if hasattr(tag, "Remove"):
                tag.Remove()
            messages.append("Temporary Material Tag cannot be assigned safely for: %s" % _object_name(obj))
            continue
        snapshot.texture_tags.append((obj, tag))
        messages.append("Assigned temporary Shadow Catcher Material Tag to: %s" % _object_name(obj))
        messages.append("  material tags after: %s" % _format_texture_tag_order(obj))

    return snapshot


def _collect_receiver_objects(root, messages):
    receivers = []
    for obj in iter_subtree(root):
        if _is_receiver_object(obj):
            receivers.append(obj)
        else:
            messages.append("Skipped non-receiver catcher object: %s" % _object_name(obj))
    return receivers


def _is_receiver_object(obj):
    if obj is None:
        return False
    for type_name in ("Onull", "Ocamera", "Olight"):
        if _check_type(obj, type_name):
            return False
    return True


def _check_type(obj, type_name):
    if not hasattr(c4d, type_name) or not hasattr(obj, "CheckType"):
        return False
    try:
        return bool(obj.CheckType(getattr(c4d, type_name)))
    except Exception:
        return False


def _is_available():
    return hasattr(c4d, "Mshadowcatcher") and hasattr(c4d, "Ttexture")


def _configure_shadow_catcher_material(material):
    _set_if_available(material, "SHADOWCATCHER_SHADOWS", True)
    _set_if_available(material, "SHADOWCATCHER_SHADOW_STRENGTH", 1.0)
    _set_if_available(material, "SHADOWCATCHER_SHADOW_LIGHTING", True)


def _set_if_available(material, param_name, value):
    if hasattr(c4d, param_name):
        material[getattr(c4d, param_name)] = value


def _set_tag_material(tag, material):
    if hasattr(tag, "SetMaterial"):
        tag.SetMaterial(material)
        return True
    if hasattr(c4d, "TEXTURETAG_MATERIAL"):
        tag[c4d.TEXTURETAG_MATERIAL] = material
        return True
    return False


def _move_tag_to_end(obj, tag, messages):
    if tag is None:
        return
    last_tag = _get_last_tag(obj, exclude_tag=tag)
    if last_tag is None:
        messages.append("Temporary Texture Tag is the only tag on catcher receiver: %s" % _object_name(obj))
        return
    if _get_next_tag(last_tag) is tag and _get_next_tag(tag) is None:
        messages.append("Temporary Texture Tag already last on catcher receiver: %s" % _object_name(obj))
        return
    if not hasattr(tag, "Remove") or not hasattr(tag, "InsertAfter"):
        messages.append("Temporary Texture Tag could not be moved to the end safely on: %s" % _object_name(obj))
        return

    tag.Remove()
    tag.InsertAfter(last_tag)
    messages.append("Moved temporary Texture Tag to the last tag position on: %s" % _object_name(obj))


def _get_last_tag(obj, exclude_tag=None):
    last = None
    tag = obj.GetFirstTag() if hasattr(obj, "GetFirstTag") else None
    while tag is not None:
        next_tag = _get_next_tag(tag)
        if tag is not exclude_tag:
            last = tag
        tag = next_tag
    return last


def _get_next_tag(tag):
    if tag is not None and hasattr(tag, "GetNext"):
        return tag.GetNext()
    return None


def _format_texture_tag_order(obj):
    tags = []
    tag = obj.GetFirstTag() if hasattr(obj, "GetFirstTag") else None
    while tag is not None:
        if _is_texture_tag(tag):
            tags.append(_tag_label(tag))
        tag = tag.GetNext() if hasattr(tag, "GetNext") else None
    return "[" + ", ".join(tags) + "]"


def _tag_is_attached(obj, expected_tag):
    tag = obj.GetFirstTag() if hasattr(obj, "GetFirstTag") else None
    while tag is not None:
        if tag is expected_tag:
            return True
        tag = tag.GetNext() if hasattr(tag, "GetNext") else None
    return False


def _is_texture_tag(tag):
    if tag is None:
        return False
    if hasattr(tag, "CheckType") and hasattr(c4d, "Ttexture"):
        try:
            return bool(tag.CheckType(c4d.Ttexture))
        except Exception:
            return False
    return False


def _tag_label(tag):
    if tag is None:
        return "<missing>"
    if hasattr(tag, "GetName"):
        name = tag.GetName()
        if name:
            return name
    return "<material tag>"


def _type_label(node):
    if node is None:
        return "<missing>"
    if hasattr(node, "GetType"):
        try:
            return str(node.GetType())
        except Exception:
            pass
    if hasattr(c4d, "Mshadowcatcher") and node is not None:
        return "Mshadowcatcher=%s" % c4d.Mshadowcatcher
    return type(node).__name__


def _object_name(obj):
    if obj is None:
        return "<missing>"
    return obj.GetName() or "<unnamed>"
