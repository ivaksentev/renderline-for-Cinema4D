"""Output name and path helpers."""

import os
import re

import constants


_UNDERSCORE_RE = re.compile(r"_+")


def slugify_name(name, fallback_prefix, index):
    text = (name or "").strip()
    chars = []

    for char in text:
        if char.isalnum():
            chars.append(char)
        else:
            chars.append("_")

    slug = _UNDERSCORE_RE.sub("_", "".join(chars)).strip("_")
    if not slug:
        slug = "%s_%03d" % (fallback_prefix, index + 1)
    return slug


def assign_unique_slugs(items, fallback_prefix):
    used = {}
    for item in items:
        base = slugify_name(item.display_name, fallback_prefix, item.index)
        slug = base
        counter = 2
        while slug.lower() in used:
            slug = "%s_%02d" % (base, counter)
            counter += 1
        used[slug.lower()] = True
        item.slug = slug
    return items


def get_extension(image_format):
    return constants.IMAGE_FORMAT_EXTENSIONS.get(image_format, "png")


def build_output_path(output_folder, product, camera, folder_mode, image_format):
    return build_product_output_path(
        output_folder=output_folder,
        product=product,
        camera=camera,
        folder_mode=folder_mode,
        image_format=image_format,
        pass_type=constants.PASS_TYPE_BEAUTY,
    )


def build_product_output_path(output_folder, product, camera, folder_mode, image_format, pass_type):
    ext = get_extension(image_format)
    suffix = _pass_suffix(pass_type)
    if folder_mode == constants.FOLDER_MODE_FLAT:
        filename = "%s__%s__%s.%s" % (product.slug, camera.slug, suffix, ext)
        return os.path.join(output_folder, filename)

    filename = "%s__%s.%s" % (camera.slug, suffix, ext)
    return os.path.join(output_folder, product.slug, filename)


def build_environment_output_path(output_folder, camera, folder_mode, image_format):
    ext = get_extension(image_format)
    if folder_mode == constants.FOLDER_MODE_FLAT:
        filename = "environment__%s__env.%s" % (camera.slug, ext)
        return os.path.join(output_folder, filename)

    filename = "environment__%s__env.%s" % (camera.slug, ext)
    return os.path.join(output_folder, "_environment", filename)


def _pass_suffix(pass_type):
    if pass_type == constants.PASS_TYPE_PRODUCT:
        return "prodshadow"
    return "beauty"


def resolve_output_path(path, overwrite_mode, reserved_paths=None):
    if reserved_paths is None:
        reserved_paths = set()

    normalized = os.path.normcase(os.path.abspath(path))
    if overwrite_mode != constants.OVERWRITE_RENAME:
        reserved_paths.add(normalized)
        return path

    if not os.path.exists(path) and normalized not in reserved_paths:
        reserved_paths.add(normalized)
        return path

    base, ext = os.path.splitext(path)
    counter = 2
    while True:
        candidate = "%s_%02d%s" % (base, counter, ext)
        normalized_candidate = os.path.normcase(os.path.abspath(candidate))
        if not os.path.exists(candidate) and normalized_candidate not in reserved_paths:
            reserved_paths.add(normalized_candidate)
            return candidate
        counter += 1
