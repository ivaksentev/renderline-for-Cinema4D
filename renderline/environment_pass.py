"""Backward-compatible wrapper for render pass queue planning."""

import queue_builder
import pass_planner


def build_render_queue(products, cameras, output_folder, folder_mode, image_format, overwrite_mode, config):
    if config is None:
        return queue_builder.build_queue(products, cameras, output_folder, folder_mode, image_format, overwrite_mode)
    return pass_planner.build_queue(products, cameras, output_folder, folder_mode, image_format, overwrite_mode, config)
