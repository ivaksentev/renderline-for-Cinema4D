"""Render Settings preset helpers.

Renderline treats RenderData entries as user-authored presets. It does not set
render engine IDs directly.
"""

import constants


def iter_render_data(doc):
    if doc is None or not hasattr(doc, "GetFirstRenderData"):
        return
    render_data = doc.GetFirstRenderData()
    while render_data is not None:
        yield render_data
        render_data = render_data.GetNext()


def list_render_settings(doc):
    items = []
    for index, render_data in enumerate(iter_render_data(doc)):
        name = render_data.GetName() or "Render Settings %03d" % (index + 1)
        items.append((index, name, render_data))
    return items


def find_render_data_by_index(doc, preset_index):
    if preset_index == constants.RENDER_SETTINGS_USE_ACTIVE:
        return None
    wanted_index = preset_index - constants.RENDER_SETTINGS_INDEX_OFFSET
    for index, render_data in enumerate(iter_render_data(doc)):
        if index == wanted_index:
            return render_data
    return None
