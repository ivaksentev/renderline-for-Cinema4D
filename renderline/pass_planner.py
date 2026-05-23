"""Render pass queue planning."""

import constants
import models
import naming
import render_mode


def build_queue(products, cameras, output_folder, folder_mode, image_format, overwrite_mode, config):
    jobs = []
    reserved_paths = set()
    mode = config.render_mode if config is not None else constants.RENDER_MODE_BEAUTY

    for pass_type in render_mode.get_passes_for_mode(mode):
        if pass_type == constants.PASS_TYPE_ENVIRONMENT:
            _append_environment_jobs(jobs, reserved_paths, cameras, output_folder, folder_mode, image_format, overwrite_mode)
        else:
            _append_product_jobs(
                jobs,
                reserved_paths,
                products,
                cameras,
                output_folder,
                folder_mode,
                image_format,
                overwrite_mode,
                pass_type,
            )
    return jobs


def _append_environment_jobs(jobs, reserved_paths, cameras, output_folder, folder_mode, image_format, overwrite_mode):
    for camera in cameras:
        raw_output_path = naming.build_environment_output_path(
            output_folder=output_folder,
            camera=camera,
            folder_mode=folder_mode,
            image_format=image_format,
        )
        output_path = naming.resolve_output_path(raw_output_path, overwrite_mode, reserved_paths)
        jobs.append(models.RenderJob(
            product=None,
            camera=camera,
            output_path=output_path,
            index=len(jobs),
            pass_type=constants.PASS_TYPE_ENVIRONMENT,
        ))


def _append_product_jobs(
    jobs,
    reserved_paths,
    products,
    cameras,
    output_folder,
    folder_mode,
    image_format,
    overwrite_mode,
    pass_type,
):
    for product in products:
        for camera in cameras:
            raw_output_path = naming.build_product_output_path(
                output_folder=output_folder,
                product=product,
                camera=camera,
                folder_mode=folder_mode,
                image_format=image_format,
                pass_type=pass_type,
            )
            output_path = naming.resolve_output_path(raw_output_path, overwrite_mode, reserved_paths)
            jobs.append(models.RenderJob(
                product=product,
                camera=camera,
                output_path=output_path,
                index=len(jobs),
                pass_type=pass_type,
            ))
