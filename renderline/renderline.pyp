"""Cinema 4D CommandData entry point for Renderline."""

import os
import sys

import c4d

_PLUGIN_DIR = os.path.dirname(__file__)
if _PLUGIN_DIR not in sys.path:
    sys.path.insert(0, _PLUGIN_DIR)

import dialog
import ids


def load_plugin_icon():
    icon_path = os.path.join(_PLUGIN_DIR, "res", "icon.png")
    if not os.path.isfile(icon_path):
        return None
    bitmap = c4d.bitmaps.BaseBitmap()
    try:
        result = bitmap.InitWith(icon_path)
    except Exception:
        return None
    if isinstance(result, tuple):
        result = result[0]
    if result != c4d.IMAGERESULT_OK:
        return None
    return bitmap


class RenderlineCommand(c4d.plugins.CommandData):
    dialog_instance = None

    def Execute(self, doc):
        if self.dialog_instance is None:
            self.dialog_instance = dialog.RenderlineDialog()
        return self.dialog_instance.Open(
            dlgtype=c4d.DLG_TYPE_ASYNC,
            pluginid=ids.PLUGIN_ID,
            defaultw=620,
            defaulth=560,
        )

    def RestoreLayout(self, secret):
        if self.dialog_instance is None:
            self.dialog_instance = dialog.RenderlineDialog()
        return self.dialog_instance.Restore(ids.PLUGIN_ID, secret)


if __name__ == "__main__":
    icon = load_plugin_icon()
    c4d.plugins.RegisterCommandPlugin(
        id=ids.PLUGIN_ID,
        str=ids.PLUGIN_NAME,
        info=0,
        icon=icon,
        help="Batch product rendering from one Cinema 4D scene.",
        dat=RenderlineCommand(),
    )
