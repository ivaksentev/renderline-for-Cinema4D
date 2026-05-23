"""Object-first render queue construction."""

import naming
import models


def build_queue(products, cameras, output_folder, folder_mode, image_format, overwrite_mode):
    jobs = []
    reserved_paths = set()
    for product in products:
        for camera in cameras:
            raw_output_path = naming.build_output_path(
                output_folder=output_folder,
                product=product,
                camera=camera,
                folder_mode=folder_mode,
                image_format=image_format,
            )
            output_path = naming.resolve_output_path(raw_output_path, overwrite_mode, reserved_paths)
            jobs.append(models.RenderJob(
                product=product,
                camera=camera,
                output_path=output_path,
                index=len(jobs),
            ))
    return jobs
