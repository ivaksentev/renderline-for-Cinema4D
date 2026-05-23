"""Render mode presets and pass planning helpers."""

import constants


MODE_LABELS = {
    constants.RENDER_MODE_BEAUTY: "Beauty",
    constants.RENDER_MODE_SPLIT_COMPOSITING: "Split for Compositing",
    constants.RENDER_MODE_PRODUCT_SHADOW: "Product + Shadow",
}

PASS_LABELS = {
    constants.PASS_TYPE_BEAUTY: "Beauty",
    constants.PASS_TYPE_ENVIRONMENT: "Environment",
    constants.PASS_TYPE_PRODUCT: "Product + Shadow",
}


def normalize_mode(render_mode):
    if render_mode in MODE_LABELS:
        return render_mode
    return constants.RENDER_MODE_BEAUTY


def get_mode_label(render_mode):
    return MODE_LABELS.get(normalize_mode(render_mode), MODE_LABELS[constants.RENDER_MODE_BEAUTY])


def get_passes_for_mode(render_mode):
    render_mode = normalize_mode(render_mode)
    if render_mode == constants.RENDER_MODE_SPLIT_COMPOSITING:
        return [constants.PASS_TYPE_ENVIRONMENT, constants.PASS_TYPE_PRODUCT]
    if render_mode == constants.RENDER_MODE_PRODUCT_SHADOW:
        return [constants.PASS_TYPE_PRODUCT]
    return [constants.PASS_TYPE_BEAUTY]


def needs_environment_root(render_mode):
    return render_mode == constants.RENDER_MODE_SPLIT_COMPOSITING


def uses_product_shadow_pass(render_mode):
    return constants.PASS_TYPE_PRODUCT in get_passes_for_mode(render_mode)
