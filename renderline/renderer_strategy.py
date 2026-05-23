"""Renderer strategy selection for render passes."""

import compositing_support
import redshift_tag_support
import shadow_catcher_support


class StandardPhysicalStrategy(object):
    name = "Standard / Physical"

    def prepare_environment_pass(self, renderer, config, messages):
        return

    def prepare_product_pass(self, renderer, config, messages):
        renderer.add_pass_tag_snapshot(compositing_support.apply_environment_product_pass(
            config.environment_root,
            True,
            messages,
        ))
        if config.catcher_root is not None:
            renderer.add_pass_tag_snapshot(shadow_catcher_support.apply_shadow_catcher_material(
                renderer.doc,
                config.catcher_root,
                messages,
            ))


class RedshiftStrategy(object):
    name = "Redshift"

    def __init__(self):
        self._logged_environment_params = False
        self._logged_catcher_params = False

    def prepare_environment_pass(self, renderer, config, messages):
        return

    def prepare_product_pass(self, renderer, config, messages):
        renderer.add_pass_tag_snapshot(redshift_tag_support.apply_environment_product_pass(
            config.environment_root,
            messages,
            log_usage=not self._logged_environment_params,
        ))
        self._logged_environment_params = True
        if config.catcher_root is not None:
            renderer.add_pass_tag_snapshot(redshift_tag_support.apply_catcher_matte(
                config.catcher_root,
                messages,
                log_usage=not self._logged_catcher_params,
            ))
            self._logged_catcher_params = True


def select_strategy(doc, config, messages):
    if config is None or not config.is_render_mode_active():
        return StandardPhysicalStrategy()
    if redshift_tag_support.redshift_render_engine_active(doc):
        if config.environment_root is None or redshift_tag_support.environment_parameters_available(config.environment_root, messages):
            messages.append("Renderer strategy: Redshift")
            return RedshiftStrategy()
        messages.append("Redshift detected, but required tag parameters are unavailable. Falling back to Standard / Physical strategy.")
    messages.append("Renderer strategy: Standard / Physical")
    return StandardPhysicalStrategy()
