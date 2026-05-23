"""Sequential RenderDocument loop for Renderline."""

import os

import c4d

import constants
import render_mode
import renderer_info
import renderer_strategy
import state_snapshot


class BatchRenderer(object):
    def __init__(self):
        self.stop_requested = False
        self.messages = []
        self.doc = None
        self.products = []
        self.jobs = []
        self.image_format = constants.IMAGE_FORMAT_PNG
        self.overwrite_mode = constants.OVERWRITE_RENAME
        self.restore_scene = True
        self.debug_keep_state = False
        self.on_message = None
        self.snapshot = None
        self.current_index = 0
        self.running = False
        self.result = None
        self._last_progress_bucket = -1
        self.environment_config = None
        self.pass_tag_snapshots = []
        self.pass_mode_overrides = []
        self.strategy = None

    def request_stop(self):
        self.stop_requested = True

    def start(
        self,
        doc,
        products,
        jobs,
        image_format,
        overwrite_mode,
        restore_scene=True,
        debug_keep_state=False,
        render_data=None,
        environment_config=None,
        on_message=None,
    ):
        if doc is None:
            raise RuntimeError("No active Cinema 4D document.")
        if not jobs:
            raise RuntimeError("Render queue is empty.")

        self.stop_requested = False
        self.messages = []
        self.doc = doc
        self.products = products
        self.jobs = jobs
        self.image_format = image_format
        self.overwrite_mode = overwrite_mode
        self.restore_scene = restore_scene
        self.debug_keep_state = debug_keep_state
        self.on_message = on_message
        self.environment_config = environment_config
        extra_mode_objects = environment_config.get_extra_mode_roots() if environment_config is not None else []
        self.snapshot = state_snapshot.capture_scene_state(
            doc,
            products,
            extra_render_data=render_data,
            extra_mode_objects=extra_mode_objects,
        )
        self.pass_tag_snapshots = []
        self.pass_mode_overrides = []
        if render_data is not None:
            if not hasattr(doc, "SetActiveRenderData"):
                raise RuntimeError("This Cinema 4D runtime cannot switch active Render Settings.")
            doc.SetActiveRenderData(render_data)
        self.messages.append("Detected renderer: %s" % renderer_info.detect_renderer_name(doc.GetActiveRenderData()))
        self.strategy = renderer_strategy.select_strategy(doc, environment_config, self.messages)
        if environment_config is not None:
            self.messages.append("Render mode: %s" % environment_config.get_render_mode_label())
            self.messages.append("Planned passes: %s" % ", ".join(
                render_mode.PASS_LABELS.get(pass_type, pass_type)
                for pass_type in render_mode.get_passes_for_mode(environment_config.render_mode)
            ))
        self.current_index = 0
        self.running = True
        self.result = {
            "completed": 0,
            "failed": 0,
            "skipped": 0,
            "stopped": False,
            "last_result": None,
        }
        self._last_progress_bucket = -1
        self._message(self.on_message, "Batch started: %d jobs" % len(jobs))

    def render_next(self):
        if not self.running:
            return self.result

        try:
            if self.stop_requested:
                self.result["stopped"] = True
                self._finish()
                return self.result

            if self.current_index >= len(self.jobs):
                self._finish()
                return self.result

            job = self.jobs[self.current_index]
            self.current_index += 1

            if self.overwrite_mode == constants.OVERWRITE_SKIP and os.path.exists(job.output_path):
                job.status = "skipped"
                self.result["skipped"] += 1
                self._message(self.on_message, "Skipped existing file: %s" % job.output_path)
                return None

            self._prepare_job(self.doc, self.products, job, self.image_format)
            self._message(self.on_message, "Rendering %03d: %s" % (
                job.index + 1,
                job.get_label(),
            ))
            self._message(self.on_message, "Output path: %s" % job.output_path)

            render_result = self._render_job(self.doc)
            job.result = render_result
            self.result["last_result"] = render_result

            if render_result == c4d.RENDERRESULT_OK:
                job.status = "done"
                self.result["completed"] += 1
                self._message(self.on_message, "Done: %s" % job.output_path)
            elif render_result == c4d.RENDERRESULT_USERBREAK:
                job.status = "stopped"
                self.result["stopped"] = True
                self._message(self.on_message, "Render stopped by user.")
                self._finish()
                return self.result
            else:
                job.status = "failed"
                job.error = "RenderDocument result: %s" % render_result
                self.result["failed"] += 1
                self._message(self.on_message, job.error)
                self._finish()
                return self.result

            if self.current_index >= len(self.jobs):
                self._finish()
                return self.result
            return None
        except Exception:
            self._finish()
            raise

    def _finish(self):
        if self.debug_keep_state:
            self._message(self.on_message, "Debug keep state enabled: scene left in final pass state")
            self.running = False
            self._message(self.on_message, "Batch finished.")
            return

        self._restore_pass_overrides()
        if self.restore_scene:
            state_snapshot.restore_scene_state(self.doc, self.snapshot)
            self._message(self.on_message, "Scene restore complete.")
        self.running = False
        self._message(self.on_message, "Batch finished.")

    def _prepare_job(self, doc, products, job, image_format):
        self._restore_pass_overrides()

        if job.pass_type == constants.PASS_TYPE_PRODUCT and job.product is not None and job.product.obj is None:
            raise RuntimeError("Product object is missing: %s" % job.product.display_name)
        if job.camera.obj is None:
            raise RuntimeError("Camera object is missing: %s" % job.camera.display_name)

        for product in products:
            obj = product.obj
            if obj is None:
                continue
            mode = c4d.MODE_ON if job.product is product else c4d.MODE_OFF
            obj.SetEditorMode(mode)
            obj.SetRenderMode(mode)

        if self.environment_config is not None and self.environment_config.enabled:
            self._prepare_environment_overrides(job)

        basedraw = doc.GetRenderBaseDraw()
        if basedraw is not None:
            basedraw.SetSceneCamera(job.camera.obj)

        output_dir = os.path.dirname(job.output_path)
        if output_dir and not os.path.isdir(output_dir):
            os.makedirs(output_dir)

        render_data = doc.GetActiveRenderData()
        if render_data is None:
            raise RuntimeError("No active render data.")
        render_data[c4d.RDATA_PATH] = job.output_path
        render_data[c4d.RDATA_SAVEIMAGE] = True
        render_data[c4d.RDATA_FORMAT] = self._format_id(image_format)
        if self.environment_config is not None and self.environment_config.enabled:
            if hasattr(c4d, "RDATA_ALPHACHANNEL"):
                render_data[c4d.RDATA_ALPHACHANNEL] = bool(self.environment_config.alpha_channel)
            else:
                self.messages.append("Alpha Channel render setting is not available in this Cinema 4D runtime.")
        c4d.EventAdd()
        self._message(self.on_message, "Scene update requested before RenderDocument.")
        self._debug_pass_state_before_render()

    def _prepare_environment_overrides(self, job):
        config = self.environment_config
        if config is None or not config.is_render_mode_active():
            return
        strategy = self.strategy or renderer_strategy.select_strategy(self.doc, config, self.messages)

        if job.pass_type == constants.PASS_TYPE_BEAUTY:
            return

        if job.pass_type == constants.PASS_TYPE_ENVIRONMENT:
            strategy.prepare_environment_pass(self, config, self.messages)
            return

        if job.pass_type != constants.PASS_TYPE_PRODUCT:
            return

        strategy.prepare_product_pass(self, config, self.messages)

    def _restore_pass_overrides(self):
        for obj, editor_mode, render_mode in reversed(self.pass_mode_overrides):
            if obj is not None:
                obj.SetEditorMode(editor_mode)
                obj.SetRenderMode(render_mode)
        self.pass_mode_overrides = []

        for snapshot in reversed(self.pass_tag_snapshots):
            if snapshot is not None:
                snapshot.restore()
        self.pass_tag_snapshots = []

    def _set_pass_mode(self, obj, mode):
        if obj is None:
            return
        self.pass_mode_overrides.append((obj, obj.GetEditorMode(), obj.GetRenderMode()))
        obj.SetEditorMode(mode)
        obj.SetRenderMode(mode)

    def set_pass_mode(self, obj, mode):
        self._set_pass_mode(obj, mode)

    def add_pass_tag_snapshot(self, snapshot):
        if snapshot is not None:
            self.pass_tag_snapshots.append(snapshot)

    def mode_off(self):
        return c4d.MODE_OFF

    def _debug_pass_state_before_render(self):
        for snapshot in self.pass_tag_snapshots:
            if snapshot is not None and hasattr(snapshot, "debug_before_render"):
                snapshot.debug_before_render()

    def _render_job(self, doc):
        render_data = doc.GetActiveRenderData()
        if render_data is None:
            raise RuntimeError("No active render data.")
        width = int(render_data[c4d.RDATA_XRES])
        height = int(render_data[c4d.RDATA_YRES])
        bmp = c4d.bitmaps.MultipassBitmap(width, height, c4d.COLORMODE_RGB)
        if bmp is None:
            raise RuntimeError("Failed to create render bitmap.")

        return c4d.documents.RenderDocument(
            doc,
            self._render_data_container(render_data),
            bmp,
            c4d.RENDERFLAGS_EXTERNAL | c4d.RENDERFLAGS_SHOWERRORS,
            prog=self._progress_callback,
            wprog=self._write_callback,
        )

    def _progress_callback(self, progress, progress_type):
        bucket = int(progress * 20.0)
        if bucket != self._last_progress_bucket:
            self._last_progress_bucket = bucket
            self.messages.append("Progress: %d%% type=%s" % (int(progress * 100.0), progress_type))

    def _write_callback(self, mode, bmp, filename, main_image, frame, render_time, streamnum, streamname):
        self.messages.append("Write callback: %s" % filename)

    def _render_data_container(self, render_data):
        if hasattr(render_data, "GetDataInstance"):
            return render_data.GetDataInstance()
        return render_data.GetData()

    def _format_id(self, image_format):
        if image_format == constants.IMAGE_FORMAT_JPG:
            return c4d.FILTER_JPG
        if image_format == constants.IMAGE_FORMAT_TIF:
            return c4d.FILTER_TIF
        return c4d.FILTER_PNG

    def _message(self, callback, message):
        self.messages.append(message)
        if callback is not None:
            callback(message)
