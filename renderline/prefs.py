"""Preferences storage through Cinema 4D plugin data."""

import c4d

import constants
import ids

PREF_OUTPUT_FOLDER = 1
PREF_FOLDER_MODE = 2
PREF_OVERWRITE_MODE = 3
PREF_IMAGE_FORMAT = 4
PREF_RESTORE_SCENE = 5
PREF_RENDER_SETTINGS_PRESET = 6
PREF_SPLIT_ENABLED = 7
PREF_RENDER_MODE = 8
PREF_SPLIT_ALPHA_CHANNEL = 12
PREF_DEBUG_KEEP_STATE = 13


def load_preferences():
    bc = c4d.plugins.GetWorldPluginData(ids.PLUGIN_ID)
    if bc is None:
        bc = c4d.BaseContainer()

    legacy_split_enabled = bc.GetBool(PREF_SPLIT_ENABLED, False)
    render_mode = bc.GetInt32(
        PREF_RENDER_MODE,
        constants.RENDER_MODE_SPLIT_COMPOSITING if legacy_split_enabled else constants.RENDER_MODE_BEAUTY,
    )
    if render_mode == 3:
        render_mode = constants.RENDER_MODE_BEAUTY

    return {
        "output_folder": bc.GetString(PREF_OUTPUT_FOLDER, ""),
        "folder_mode": bc.GetInt32(PREF_FOLDER_MODE, constants.FOLDER_MODE_SUBFOLDERS),
        "overwrite_mode": bc.GetInt32(PREF_OVERWRITE_MODE, constants.OVERWRITE_RENAME),
        "image_format": bc.GetInt32(PREF_IMAGE_FORMAT, constants.IMAGE_FORMAT_PNG),
        "restore_scene": bc.GetBool(PREF_RESTORE_SCENE, True),
        "render_settings_preset": bc.GetInt32(PREF_RENDER_SETTINGS_PRESET, constants.RENDER_SETTINGS_USE_ACTIVE),
        "render_mode": render_mode,
        "split_enabled": legacy_split_enabled,
        "split_alpha_channel": bc.GetBool(PREF_SPLIT_ALPHA_CHANNEL, True),
        "debug_keep_state": bc.GetBool(PREF_DEBUG_KEEP_STATE, False),
    }


def save_preferences(values):
    bc = c4d.BaseContainer()
    bc.SetString(PREF_OUTPUT_FOLDER, values.get("output_folder", ""))
    bc.SetInt32(PREF_FOLDER_MODE, int(values.get("folder_mode", constants.FOLDER_MODE_SUBFOLDERS)))
    bc.SetInt32(PREF_OVERWRITE_MODE, int(values.get("overwrite_mode", constants.OVERWRITE_RENAME)))
    bc.SetInt32(PREF_IMAGE_FORMAT, int(values.get("image_format", constants.IMAGE_FORMAT_PNG)))
    bc.SetBool(PREF_RESTORE_SCENE, bool(values.get("restore_scene", True)))
    bc.SetInt32(
        PREF_RENDER_SETTINGS_PRESET,
        int(values.get("render_settings_preset", constants.RENDER_SETTINGS_USE_ACTIVE)),
    )
    render_mode = int(values.get("render_mode", constants.RENDER_MODE_BEAUTY))
    bc.SetInt32(PREF_RENDER_MODE, render_mode)
    bc.SetBool(PREF_SPLIT_ENABLED, render_mode != constants.RENDER_MODE_BEAUTY)
    bc.SetBool(PREF_SPLIT_ALPHA_CHANNEL, bool(values.get("split_alpha_channel", True)))
    bc.SetBool(PREF_DEBUG_KEEP_STATE, bool(values.get("debug_keep_state", False)))
    return c4d.plugins.SetWorldPluginData(ids.PLUGIN_ID, bc)
