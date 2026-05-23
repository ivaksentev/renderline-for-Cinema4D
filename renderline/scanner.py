"""Scene scanning helpers.

This module must not modify the scene.
"""

import c4d

import constants
import models
import naming


def iter_direct_children(root):
    child = root.GetDown() if root is not None else None
    while child is not None:
        yield child
        child = child.GetNext()


def get_object_name(obj):
    if obj is None:
        return ""
    return obj.GetName() or ""


def is_camera_object(obj):
    if obj is None:
        return False
    return _matches_c4d_type(obj, "Ocamera") or _matches_c4d_type(obj, "Orscamera")


def _matches_c4d_type(obj, type_name):
    if not hasattr(c4d, type_name):
        return False
    type_id = getattr(c4d, type_name)
    if hasattr(obj, "CheckType"):
        try:
            return bool(obj.CheckType(type_id))
        except Exception:
            return False
    if hasattr(obj, "GetType"):
        try:
            return obj.GetType() == type_id
        except Exception:
            return False
    return False


def scan_scene(products_root, cameras_root):
    warnings = []
    products = []
    cameras = []

    if products_root is None:
        warnings.append("Products Root is not set.")
    else:
        for index, obj in enumerate(iter_direct_children(products_root)):
            products.append(models.ProductItem(
                obj=obj,
                display_name=get_object_name(obj),
                slug="",
                index=index,
            ))
        if not products:
            warnings.append("Products Root has no direct children.")

    if cameras_root is None:
        warnings.append("Cameras Root is not set.")
    elif is_camera_object(cameras_root):
        cameras.append(models.CameraItem(
            obj=cameras_root,
            display_name=get_object_name(cameras_root),
            slug="",
            index=0,
        ))
    else:
        for index, obj in enumerate(iter_direct_children(cameras_root)):
            name = get_object_name(obj)
            if is_camera_object(obj):
                cameras.append(models.CameraItem(
                    obj=obj,
                    display_name=name,
                    slug="",
                    index=len(cameras),
                ))
            else:
                warnings.append("Skipped non-camera child under Cameras Root: %s" % (name or "<unnamed>"))
        if not cameras:
            warnings.append("Cameras Root is not a camera and has no direct camera children.")

    naming.assign_unique_slugs(products, constants.FALLBACK_PRODUCT)
    naming.assign_unique_slugs(cameras, constants.FALLBACK_CAMERA)
    return models.ScanResult(products=products, cameras=cameras, warnings=warnings)
