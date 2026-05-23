"""GeDialog UI for Renderline."""

import os

import c4d

import constants
import environment_config
import environment_pass
import environment_validation
import ids
import logutil
import prefs
import render_settings
import renderer_info
import render_mode
import renderer
import scanner


class RenderlineDialog(c4d.gui.GeDialog):
    def __init__(self):
        c4d.gui.GeDialog.__init__(self)
        self.products_link = None
        self.cameras_link = None
        self.environment_link = None
        self.catcher_link = None
        self.scan_result = None
        self.jobs = []
        self.env_config = environment_config.EnvironmentRenderConfig()
        self.stop_requested = False
        self.batch_renderer = renderer.BatchRenderer()
        self.render_messages = []
        self.is_rendering = False
        self.preset_warning = ""

    def CreateLayout(self):
        self.SetTitle(ids.PLUGIN_NAME)

        self.GroupBegin(2000, c4d.BFH_SCALEFIT | c4d.BFV_TOP, 2, 0, "Roots", 0)
        self.GroupBorder(c4d.BORDER_GROUP_IN)
        self.GroupBorderSpace(8, 8, 8, 8)
        self.GroupSpace(8, 4)

        self.AddStaticText(0, c4d.BFH_LEFT, name="Products Root")
        self.products_link = self.AddCustomGui(
            ids.ID_PRODUCTS_ROOT_LINK,
            c4d.CUSTOMGUI_LINKBOX,
            "Products Root",
            c4d.BFH_SCALEFIT,
            300,
            0,
            c4d.BaseContainer(),
        )

        self.AddStaticText(0, c4d.BFH_LEFT, name="Cameras Root")
        self.cameras_link = self.AddCustomGui(
            ids.ID_CAMERAS_ROOT_LINK,
            c4d.CUSTOMGUI_LINKBOX,
            "Cameras Root",
            c4d.BFH_SCALEFIT,
            300,
            0,
            c4d.BaseContainer(),
        )

        self.AddStaticText(0, c4d.BFH_LEFT, name="Environment Root")
        self.environment_link = self.AddCustomGui(
            ids.ID_ENVIRONMENT_ROOT_LINK,
            c4d.CUSTOMGUI_LINKBOX,
            "Environment Root",
            c4d.BFH_SCALEFIT,
            300,
            0,
            c4d.BaseContainer(),
        )

        self.AddStaticText(0, c4d.BFH_LEFT, name="Catcher Objects")
        self.catcher_link = self.AddCustomGui(
            ids.ID_CATCHER_ROOT_LINK,
            c4d.CUSTOMGUI_LINKBOX,
            "Catcher Objects",
            c4d.BFH_SCALEFIT,
            300,
            0,
            c4d.BaseContainer(),
        )
        self.AddStaticText(0, c4d.BFH_LEFT, name="")
        self.AddStaticText(
            0,
            c4d.BFH_SCALEFIT,
            name="Use a separate receiver object/group, not part of Environment Root in this version.",
        )

        self.AddStaticText(0, c4d.BFH_LEFT, name="Output Folder")
        self.GroupBegin(2001, c4d.BFH_SCALEFIT, 3, 0, "", 0)
        self.AddEditText(ids.ID_OUTPUT_FOLDER_TEXT, c4d.BFH_SCALEFIT)
        self.AddButton(ids.ID_OUTPUT_FOLDER_BROWSE, c4d.BFH_RIGHT, name="Browse...")
        self.AddButton(ids.ID_OUTPUT_FOLDER_OPEN, c4d.BFH_RIGHT, name="Open Output Folder")
        self.GroupEnd()
        self.GroupEnd()

        self.GroupBegin(2010, c4d.BFH_SCALEFIT | c4d.BFV_TOP, 2, 0, "Settings", 0)
        self.GroupBorder(c4d.BORDER_GROUP_IN)
        self.GroupBorderSpace(8, 8, 8, 8)
        self.GroupSpace(8, 4)

        self.AddStaticText(0, c4d.BFH_LEFT, name="Folder Mode")
        self.AddComboBox(ids.ID_FOLDER_MODE, c4d.BFH_SCALEFIT)
        self.AddChild(ids.ID_FOLDER_MODE, constants.FOLDER_MODE_SUBFOLDERS, "Product subfolders")
        self.AddChild(ids.ID_FOLDER_MODE, constants.FOLDER_MODE_FLAT, "Flat filenames")

        self.AddStaticText(0, c4d.BFH_LEFT, name="Overwrite Mode")
        self.AddComboBox(ids.ID_OVERWRITE_MODE, c4d.BFH_SCALEFIT)
        self.AddChild(ids.ID_OVERWRITE_MODE, constants.OVERWRITE_SKIP, "Skip existing")
        self.AddChild(ids.ID_OVERWRITE_MODE, constants.OVERWRITE_RENAME, "Auto-rename")
        self.AddChild(ids.ID_OVERWRITE_MODE, constants.OVERWRITE_OVERWRITE, "Overwrite")

        self.AddStaticText(0, c4d.BFH_LEFT, name="Image Format")
        self.AddComboBox(ids.ID_IMAGE_FORMAT, c4d.BFH_SCALEFIT)
        self.AddChild(ids.ID_IMAGE_FORMAT, constants.IMAGE_FORMAT_PNG, "PNG")
        self.AddChild(ids.ID_IMAGE_FORMAT, constants.IMAGE_FORMAT_JPG, "JPG")
        self.AddChild(ids.ID_IMAGE_FORMAT, constants.IMAGE_FORMAT_TIF, "TIF")

        self.AddStaticText(0, c4d.BFH_LEFT, name="Render Settings")
        self.AddComboBox(ids.ID_RENDER_SETTINGS_PRESET, c4d.BFH_SCALEFIT)

        self.AddStaticText(0, c4d.BFH_LEFT, name="")
        self.AddStaticText(ids.ID_CURRENT_RENDERER_TEXT, c4d.BFH_SCALEFIT, name="Current Renderer: Unknown")

        self.AddStaticText(0, c4d.BFH_LEFT, name="Render Mode")
        self.AddComboBox(ids.ID_RENDER_MODE, c4d.BFH_SCALEFIT)
        self.AddChild(ids.ID_RENDER_MODE, constants.RENDER_MODE_BEAUTY, "Beauty")
        self.AddChild(ids.ID_RENDER_MODE, constants.RENDER_MODE_SPLIT_COMPOSITING, "Split for Compositing")
        self.AddChild(ids.ID_RENDER_MODE, constants.RENDER_MODE_PRODUCT_SHADOW, "Product + Shadow")

        self.AddStaticText(0, c4d.BFH_LEFT, name="")
        self.AddCheckbox(ids.ID_RESTORE_SCENE, c4d.BFH_LEFT, 0, 0, "Restore scene after render")
        self.AddStaticText(0, c4d.BFH_LEFT, name="")
        self.AddCheckbox(ids.ID_SPLIT_ALPHA_CHANNEL, c4d.BFH_LEFT, 0, 0, "Enable Alpha Channel for Pass Renders")
        self.AddStaticText(0, c4d.BFH_LEFT, name="")
        self.AddCheckbox(ids.ID_DEBUG_KEEP_STATE, c4d.BFH_LEFT, 0, 0, "Debug: keep scene in final pass state")
        self.GroupEnd()

        self.GroupBegin(2020, c4d.BFH_SCALEFIT | c4d.BFV_TOP, 3, 0, "", 0)
        self.GroupSpace(6, 4)
        self.AddButton(ids.ID_SCAN, c4d.BFH_SCALEFIT, name="Scan & Build")
        self.AddButton(ids.ID_RENDER, c4d.BFH_SCALEFIT, name="Render")
        self.AddButton(ids.ID_STOP, c4d.BFH_SCALEFIT, name="Stop")
        self.GroupEnd()

        self.AddStaticText(ids.ID_STATUS_TEXT, c4d.BFH_SCALEFIT, name=constants.STATUS_IDLE)
        self.AddMultiLineEditText(ids.ID_PREVIEW_TEXT, c4d.BFH_SCALEFIT | c4d.BFV_TOP, 500, 120)
        return True

    def InitValues(self):
        values = prefs.load_preferences()
        self._populate_render_settings_menu(values["render_settings_preset"])
        self.SetString(ids.ID_OUTPUT_FOLDER_TEXT, values["output_folder"])
        self.SetInt32(ids.ID_FOLDER_MODE, values["folder_mode"])
        self.SetInt32(ids.ID_OVERWRITE_MODE, values["overwrite_mode"])
        self.SetInt32(ids.ID_IMAGE_FORMAT, values["image_format"])
        self.SetBool(ids.ID_RESTORE_SCENE, values["restore_scene"])
        self.SetInt32(ids.ID_RENDER_MODE, render_mode.normalize_mode(values["render_mode"]))
        self.SetBool(ids.ID_SPLIT_ALPHA_CHANNEL, values["split_alpha_channel"])
        self.SetBool(ids.ID_DEBUG_KEEP_STATE, values["debug_keep_state"])
        self._update_current_renderer_label()
        self.SetString(ids.ID_PREVIEW_TEXT, "Select roots and click Scan & Build.")
        self.Enable(ids.ID_RENDER, False)
        self.Enable(ids.ID_STOP, False)
        return True

    def Command(self, command_id, msg):
        if command_id == ids.ID_OUTPUT_FOLDER_BROWSE:
            self._browse_output_folder()
            return True
        if command_id == ids.ID_OUTPUT_FOLDER_OPEN:
            self._open_output_folder()
            return True
        if command_id == ids.ID_SCAN:
            self._scan_and_build()
            return True
        if command_id == ids.ID_RENDER:
            self._render()
            return True
        if command_id == ids.ID_STOP:
            self.stop_requested = True
            self.batch_renderer.request_stop()
            self.SetString(ids.ID_STATUS_TEXT, constants.STATUS_STOPPED)
            return True
        if command_id == ids.ID_RENDER_MODE:
            self.env_config = self._build_environment_config()
            self.jobs = []
            self.Enable(ids.ID_RENDER, False)
            if self.scan_result is not None:
                self.SetString(ids.ID_PREVIEW_TEXT, self._format_scan_preview())
                self.SetString(ids.ID_STATUS_TEXT, "Render mode changed. Scan & Build again.")
            self._save_preferences()
            return True
        if command_id == ids.ID_RENDER_SETTINGS_PRESET:
            self._update_current_renderer_label()
            self._save_preferences()
            return True
        return True

    def DestroyWindow(self):
        self._save_preferences()

    def _browse_output_folder(self):
        current = self.GetString(ids.ID_OUTPUT_FOLDER_TEXT) or ""
        path = c4d.storage.LoadDialog(
            type=c4d.FILESELECTTYPE_ANYTHING,
            title="Choose Output Folder",
            flags=c4d.FILESELECT_DIRECTORY,
            def_path=current,
        )
        if path:
            self.SetString(ids.ID_OUTPUT_FOLDER_TEXT, path)
            self._save_preferences()

    def _open_output_folder(self):
        output_folder = self.GetString(ids.ID_OUTPUT_FOLDER_TEXT) or ""
        if not output_folder:
            self.SetString(ids.ID_STATUS_TEXT, "Output Folder is not set.")
            return
        try:
            if not os.path.isdir(output_folder):
                os.makedirs(output_folder)
            if hasattr(os, "startfile"):
                os.startfile(output_folder)
                self.SetString(ids.ID_STATUS_TEXT, "Output Folder opened.")
            else:
                self.SetString(ids.ID_STATUS_TEXT, "Open Output Folder is not supported on this OS.")
        except Exception as exc:
            self.SetString(ids.ID_STATUS_TEXT, "Open Output Folder failed: %s" % exc)

    def _get_link(self, link_gui):
        doc = c4d.documents.GetActiveDocument()
        if doc is None or link_gui is None:
            return None
        return link_gui.GetLink(doc, getattr(c4d, "Obase", 0))

    def _scan(self):
        self._populate_render_settings_menu(self.GetInt32(ids.ID_RENDER_SETTINGS_PRESET))
        self._update_current_renderer_label()
        products_root = self._get_link(self.products_link)
        cameras_root = self._get_link(self.cameras_link)
        self.scan_result = scanner.scan_scene(products_root, cameras_root)
        self.env_config = self._build_environment_config()
        environment_validation.validate_environment_config(self.env_config, products_root, cameras_root)
        self.jobs = []
        self.SetString(ids.ID_PREVIEW_TEXT, self._format_scan_preview())
        self.SetString(ids.ID_STATUS_TEXT, constants.STATUS_SCANNED)
        self.Enable(ids.ID_RENDER, False)
        self._save_preferences()

    def _scan_and_build(self):
        self._scan()
        if self.scan_result is not None and self.scan_result.is_valid:
            self._build_queue()

    def _build_queue(self):
        if self.scan_result is None or not self.scan_result.is_valid:
            self.SetString(ids.ID_STATUS_TEXT, "Scan & Build first.")
            return
        output_folder = self.GetString(ids.ID_OUTPUT_FOLDER_TEXT) or ""
        folder_mode = self.GetInt32(ids.ID_FOLDER_MODE)
        image_format = self.GetInt32(ids.ID_IMAGE_FORMAT)
        overwrite_mode = self.GetInt32(ids.ID_OVERWRITE_MODE)
        self.env_config = self._build_environment_config()
        products_root = self._get_link(self.products_link)
        cameras_root = self._get_link(self.cameras_link)
        environment_validation.validate_environment_config(self.env_config, products_root, cameras_root)
        self.jobs = environment_pass.build_render_queue(
            self.scan_result.products,
            self.scan_result.cameras,
            output_folder,
            folder_mode,
            image_format,
            overwrite_mode,
            self.env_config,
        )
        self.SetString(ids.ID_PREVIEW_TEXT, self._format_scan_preview(include_jobs=True))
        if self.env_config.errors:
            self.SetString(ids.ID_STATUS_TEXT, "Render mode setup error.")
        else:
            self.SetString(ids.ID_STATUS_TEXT, "%d jobs ready." % len(self.jobs))
        self.Enable(ids.ID_RENDER, bool(self.jobs) and bool(output_folder) and not self.env_config.errors)
        self._save_preferences()

    def _render(self):
        if not self.jobs:
            self.SetString(ids.ID_STATUS_TEXT, "Scan & Build first.")
            return
        if not (self.GetString(ids.ID_OUTPUT_FOLDER_TEXT) or ""):
            self.SetString(ids.ID_STATUS_TEXT, "Output Folder is not set.")
            return

        doc = c4d.documents.GetActiveDocument()
        image_format = self.GetInt32(ids.ID_IMAGE_FORMAT)
        overwrite_mode = self.GetInt32(ids.ID_OVERWRITE_MODE)
        restore_scene = self.GetBool(ids.ID_RESTORE_SCENE)
        debug_keep_state = self.GetBool(ids.ID_DEBUG_KEEP_STATE)
        selected_render_data = self._get_selected_render_data(doc)
        self._update_current_renderer_label(selected_render_data)
        self.env_config = self._build_environment_config()
        products_root = self._get_link(self.products_link)
        cameras_root = self._get_link(self.cameras_link)
        environment_validation.validate_environment_config(self.env_config, products_root, cameras_root)
        if self.env_config.errors:
            self.SetString(ids.ID_STATUS_TEXT, "Render mode setup error.")
            self.SetString(ids.ID_PREVIEW_TEXT, self._format_scan_preview(include_jobs=True))
            return

        self.render_messages = []
        self.render_messages.append("Detected renderer: %s" % self._detect_current_renderer(selected_render_data))
        self.render_messages.append("Cinema 4D may be busy during each render job.")
        self.stop_requested = False
        self.Enable(ids.ID_RENDER, False)
        self.Enable(ids.ID_STOP, True)
        self.SetString(ids.ID_STATUS_TEXT, "Rendering. Cinema 4D may be busy during each job.")

        try:
            self.batch_renderer.start(
                doc=doc,
                products=self.scan_result.products,
                jobs=self.jobs,
                image_format=image_format,
                overwrite_mode=overwrite_mode,
                restore_scene=restore_scene,
                debug_keep_state=debug_keep_state,
                render_data=selected_render_data,
                environment_config=self.env_config,
                on_message=self._append_render_message,
            )
            self.is_rendering = True
            self.SetTimer(100)
        except Exception as exc:
            self.SetString(ids.ID_STATUS_TEXT, "%s: %s" % (constants.STATUS_ERROR, exc))
            self.render_messages.append("Error: %s" % exc)
            self.is_rendering = False
            self.Enable(ids.ID_RENDER, bool(self.jobs))
            self.Enable(ids.ID_STOP, False)
            self.SetString(ids.ID_PREVIEW_TEXT, self._format_scan_preview(include_jobs=True))

    def Timer(self, msg):
        if not self.is_rendering:
            self.SetTimer(0)
            return

        try:
            result = self.batch_renderer.render_next()
        except Exception as exc:
            self.batch_renderer.request_stop()
            self.is_rendering = False
            self.SetTimer(0)
            self.SetString(ids.ID_STATUS_TEXT, "%s: %s" % (constants.STATUS_ERROR, exc))
            self.render_messages.append("Error: %s" % exc)
            self.Enable(ids.ID_RENDER, bool(self.jobs))
            self.Enable(ids.ID_STOP, False)
            self.SetString(ids.ID_PREVIEW_TEXT, self._format_scan_preview(include_jobs=True))
            return

        self.SetString(ids.ID_PREVIEW_TEXT, self._format_scan_preview(include_jobs=True))
        if result is None:
            return

        self.is_rendering = False
        self.SetTimer(0)
        if result["stopped"]:
            self.SetString(ids.ID_STATUS_TEXT, constants.STATUS_STOPPED)
        elif result["failed"]:
            self.SetString(ids.ID_STATUS_TEXT, "%s: %d failed" % (constants.STATUS_ERROR, result["failed"]))
        else:
            self.SetString(ids.ID_STATUS_TEXT, "%s: %d completed, %d skipped" % (
                constants.STATUS_DONE,
                result["completed"],
                result["skipped"],
            ))
        self._write_log(result)
        self.Enable(ids.ID_RENDER, bool(self.jobs))
        self.Enable(ids.ID_STOP, False)

    def _save_preferences(self):
        values = {
            "output_folder": self.GetString(ids.ID_OUTPUT_FOLDER_TEXT) or "",
            "folder_mode": self.GetInt32(ids.ID_FOLDER_MODE),
            "overwrite_mode": self.GetInt32(ids.ID_OVERWRITE_MODE),
            "image_format": self.GetInt32(ids.ID_IMAGE_FORMAT),
            "restore_scene": self.GetBool(ids.ID_RESTORE_SCENE),
            "render_settings_preset": self.GetInt32(ids.ID_RENDER_SETTINGS_PRESET),
            "render_mode": self.GetInt32(ids.ID_RENDER_MODE),
            "split_alpha_channel": self.GetBool(ids.ID_SPLIT_ALPHA_CHANNEL),
            "debug_keep_state": self.GetBool(ids.ID_DEBUG_KEEP_STATE),
        }
        prefs.save_preferences(values)

    def _build_environment_config(self):
        return environment_config.EnvironmentRenderConfig(
            render_mode_id=self.GetInt32(ids.ID_RENDER_MODE),
            environment_root=self._get_link(self.environment_link),
            catcher_root=self._get_link(self.catcher_link),
            alpha_channel=self.GetBool(ids.ID_SPLIT_ALPHA_CHANNEL),
            debug_keep_state=self.GetBool(ids.ID_DEBUG_KEEP_STATE),
        )

    def _populate_render_settings_menu(self, selected_id):
        doc = c4d.documents.GetActiveDocument()
        active = doc.GetActiveRenderData() if doc is not None else None

        self.FreeChildren(ids.ID_RENDER_SETTINGS_PRESET)
        self.AddChild(
            ids.ID_RENDER_SETTINGS_PRESET,
            constants.RENDER_SETTINGS_USE_ACTIVE,
            "Use Active Render Settings",
        )

        valid_ids = {constants.RENDER_SETTINGS_USE_ACTIVE}
        self.preset_warning = ""
        try:
            for index, name, render_data in render_settings.list_render_settings(doc):
                child_id = constants.RENDER_SETTINGS_INDEX_OFFSET + index
                label = name
                if render_data is active:
                    label = "%s (active)" % label
                self.AddChild(ids.ID_RENDER_SETTINGS_PRESET, child_id, label)
                valid_ids.add(child_id)
        except Exception as exc:
            self.preset_warning = "Render Settings list unavailable: %s" % exc

        if selected_id not in valid_ids:
            selected_id = constants.RENDER_SETTINGS_USE_ACTIVE
        self.SetInt32(ids.ID_RENDER_SETTINGS_PRESET, selected_id)

    def _get_selected_render_data(self, doc):
        selected_id = self.GetInt32(ids.ID_RENDER_SETTINGS_PRESET)
        render_data = render_settings.find_render_data_by_index(doc, selected_id)
        if selected_id != constants.RENDER_SETTINGS_USE_ACTIVE and render_data is None:
            raise RuntimeError("Selected Render Settings preset is not available.")
        return render_data

    def _detect_current_renderer(self, selected_render_data=None):
        doc = c4d.documents.GetActiveDocument()
        render_data = selected_render_data
        if render_data is None and doc is not None:
            render_data = doc.GetActiveRenderData()
        return renderer_info.detect_renderer_name(render_data)

    def _update_current_renderer_label(self, selected_render_data=None):
        renderer_name = self._detect_current_renderer(selected_render_data)
        self.SetString(ids.ID_CURRENT_RENDERER_TEXT, "Current Renderer: %s" % renderer_name)
        return renderer_name

    def _append_render_message(self, message):
        self.render_messages.append(message)
        self.SetString(ids.ID_PREVIEW_TEXT, self._format_scan_preview(include_jobs=True))

    def _write_log(self, result):
        output_folder = self.GetString(ids.ID_OUTPUT_FOLDER_TEXT) or ""
        try:
            path = logutil.write_batch_log(output_folder, self.jobs, self.batch_renderer.messages, result)
            if path:
                self.render_messages.append("Log written: %s" % path)
        except Exception as exc:
            self.render_messages.append("Log write failed: %s" % exc)
        self.SetString(ids.ID_PREVIEW_TEXT, self._format_scan_preview(include_jobs=True))

    def _format_scan_preview(self, include_jobs=False):
        if self.scan_result is None:
            return "No scan result."

        lines = []
        lines.append("Products (%d):" % len(self.scan_result.products))
        for item in self.scan_result.products:
            lines.append("  %03d  %s  ->  %s" % (item.index + 1, item.display_name or "<unnamed>", item.slug))

        lines.append("")
        lines.append("Cameras (%d):" % len(self.scan_result.cameras))
        for item in self.scan_result.cameras:
            lines.append("  %03d  %s  ->  %s" % (item.index + 1, item.display_name or "<unnamed>", item.slug))

        if include_jobs:
            lines.append("")
            lines.append("Jobs (%d):" % len(self.jobs))
            for job in self.jobs[:20]:
                lines.append("  %03d  [%s] [%s] %s" % (job.index + 1, job.pass_type, job.status, job.output_path))
            if len(self.jobs) > 20:
                lines.append("  ... %d more" % (len(self.jobs) - 20))

        lines.append("")
        lines.append("Render Mode:")
        lines.append("  mode: %s" % self.env_config.get_render_mode_label())
        lines.append("  passes: %s" % ", ".join(render_mode.PASS_LABELS.get(pass_type, pass_type) for pass_type in render_mode.get_passes_for_mode(self.env_config.render_mode)))
        lines.append("  alpha channel: %s" % self.env_config.alpha_channel)
        lines.append("  debug keep state: %s" % self.env_config.debug_keep_state)
        lines.append("  environment root: %s" % (self.env_config.environment_root.GetName() if self.env_config.environment_root else "<not set>"))
        lines.append("  catcher objects: %s" % (self.env_config.catcher_root.GetName() if self.env_config.catcher_root else "<not set>"))
        for warning in self.env_config.warnings:
            lines.append("  warning: %s" % warning)
        for error in self.env_config.errors:
            lines.append("  error: %s" % error)

        if self.render_messages:
            lines.append("")
            lines.append("Render log:")
            for message in self.render_messages[-10:]:
                lines.append("  %s" % message)

        if self.preset_warning:
            lines.append("")
            lines.append("Render Settings:")
            lines.append("  - %s" % self.preset_warning)

        if self.scan_result.warnings:
            lines.append("")
            lines.append("Warnings:")
            for warning in self.scan_result.warnings:
                lines.append("  - %s" % warning)
        return "\n".join(lines)
