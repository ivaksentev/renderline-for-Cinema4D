"""Validation helpers for product/environment render modes."""

import constants
import render_mode

def same_object(left, right):
    return left is not None and right is not None and left == right


def is_descendant_of(candidate, parent):
    if candidate is None or parent is None:
        return False
    node = candidate.GetUp()
    while node is not None:
        if node == parent:
            return True
        node = node.GetUp()
    return False


def validate_environment_config(config, products_root, cameras_root):
    config.warnings = []
    config.errors = []

    if not config.enabled:
        return config

    if render_mode.needs_environment_root(config.render_mode) and config.environment_root is None:
        config.errors.append("Environment Root is not set.")

    if config.render_mode == constants.RENDER_MODE_PRODUCT_SHADOW and config.catcher_root is None:
        config.errors.append("Product + Shadow mode requires Catcher Objects to avoid rendering product without a shadow catcher.")

    if config.render_mode == constants.RENDER_MODE_SPLIT_COMPOSITING and config.catcher_root is None:
        config.warnings.append("Catcher Objects are not set; Product + Shadow pass will render product without a shadow catcher.")

    if same_object(config.environment_root, products_root):
        config.errors.append("Environment Root must not be the same object as Products Root.")
    if same_object(config.environment_root, cameras_root):
        config.errors.append("Environment Root must not be the same object as Cameras Root.")
    if same_object(config.catcher_root, products_root):
        config.errors.append("Catcher Objects must not be the same object as Products Root.")
    if same_object(config.catcher_root, cameras_root):
        config.errors.append("Catcher Objects must not be the same object as Cameras Root.")
    if same_object(config.catcher_root, config.environment_root):
        config.errors.append("Catcher Objects must not be the same object as Environment Root in this version.")

    if is_descendant_of(config.catcher_root, products_root):
        config.errors.append("Catcher Objects must not be inside Products Root.")
    if is_descendant_of(products_root, config.environment_root):
        config.errors.append("Products Root must not be inside Environment Root.")
    if is_descendant_of(config.environment_root, products_root):
        config.errors.append("Environment Root must not be inside Products Root.")
    if is_descendant_of(config.catcher_root, config.environment_root):
        config.warnings.append("Catcher Objects are inside Environment Root; keep them separate in this version for reliable Product + Shadow output.")
    if is_descendant_of(config.environment_root, config.catcher_root):
        config.errors.append("Environment Root must not be inside Catcher Objects.")

    return config
