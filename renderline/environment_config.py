"""Render mode configuration."""

import constants
import render_mode


class EnvironmentRenderConfig(object):
    def __init__(
        self,
        render_mode_id=constants.RENDER_MODE_BEAUTY,
        enabled=None,
        environment_root=None,
        catcher_root=None,
        alpha_channel=True,
        debug_keep_state=False,
    ):
        if enabled is not None and render_mode_id == constants.RENDER_MODE_BEAUTY and enabled:
            render_mode_id = constants.RENDER_MODE_SPLIT_COMPOSITING
        self.render_mode = render_mode.normalize_mode(render_mode_id)
        self.enabled = self.render_mode != constants.RENDER_MODE_BEAUTY
        self.environment_root = environment_root
        self.catcher_root = catcher_root
        self.alpha_channel = alpha_channel
        self.debug_keep_state = debug_keep_state
        self.warnings = []
        self.errors = []

    def is_render_mode_active(self):
        return self.enabled and not self.errors

    def get_extra_mode_roots(self):
        roots = []
        if self.catcher_root is not None:
            roots.append(self.catcher_root)
        return roots

    def get_render_mode_label(self):
        return render_mode.get_mode_label(self.render_mode)

    def uses_product_shadow_pass(self):
        return render_mode.uses_product_shadow_pass(self.render_mode)
