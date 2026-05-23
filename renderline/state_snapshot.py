"""Scene state snapshot/restore for the render step."""

import c4d


class SceneStateSnapshot(object):
    def __init__(self):
        self.product_modes = []
        self.render_camera = None
        self.active_render_data = None
        self.render_data_values = []


def _capture_render_data_values(render_data):
    if render_data is None:
        return None
    alpha_channel = None
    if hasattr(c4d, "RDATA_ALPHACHANNEL"):
        alpha_channel = render_data[c4d.RDATA_ALPHACHANNEL]
    return (
        render_data,
        render_data[c4d.RDATA_PATH],
        render_data[c4d.RDATA_SAVEIMAGE],
        render_data[c4d.RDATA_FORMAT],
        alpha_channel,
    )


def capture_scene_state(doc, products, extra_render_data=None, extra_mode_objects=None):
    snapshot = SceneStateSnapshot()
    seen_mode_objects = []
    for product in products:
        obj = product.obj
        if obj is None:
            continue
        seen_mode_objects.append(obj)
        snapshot.product_modes.append((obj, obj.GetEditorMode(), obj.GetRenderMode()))

    for obj in extra_mode_objects or []:
        if obj is None or any(obj == existing for existing in seen_mode_objects):
            continue
        seen_mode_objects.append(obj)
        snapshot.product_modes.append((obj, obj.GetEditorMode(), obj.GetRenderMode()))

    if doc is not None:
        basedraw = doc.GetRenderBaseDraw()
        if basedraw is not None:
            snapshot.render_camera = basedraw.GetSceneCamera(doc)
        render_data = doc.GetActiveRenderData()
        snapshot.active_render_data = render_data
        if render_data is not None:
            snapshot.render_data_values.append(_capture_render_data_values(render_data))
        if extra_render_data is not None and extra_render_data is not render_data:
            snapshot.render_data_values.append(_capture_render_data_values(extra_render_data))
    return snapshot


def restore_scene_state(doc, snapshot):
    if doc is None or snapshot is None:
        return

    for obj, editor_mode, render_mode in snapshot.product_modes:
        if obj is None:
            continue
        obj.SetEditorMode(editor_mode)
        obj.SetRenderMode(render_mode)

    basedraw = doc.GetRenderBaseDraw()
    if basedraw is not None:
        basedraw.SetSceneCamera(snapshot.render_camera)

    for render_data, render_path, save_image, image_format, alpha_channel in snapshot.render_data_values:
        if render_data is None:
            continue
        render_data[c4d.RDATA_PATH] = render_path
        render_data[c4d.RDATA_SAVEIMAGE] = save_image
        render_data[c4d.RDATA_FORMAT] = image_format
        if alpha_channel is not None and hasattr(c4d, "RDATA_ALPHACHANNEL"):
            render_data[c4d.RDATA_ALPHACHANNEL] = alpha_channel

    if snapshot.active_render_data is not None:
        if hasattr(doc, "SetActiveRenderData"):
            doc.SetActiveRenderData(snapshot.active_render_data)

    c4d.EventAdd()
