# Официальные источники Maxon

Ниже список официальных источников, на которые опирается ТЗ. Используй их как первичный reference во время разработки.

## 1. Актуальная Python SDK документация

- Cinema 4D Python SDK index:
  https://developers.maxon.net/docs/py/

## 2. Документация по `c4d.documents` и `RenderDocument()`

- `c4d.documents`:
  https://developers.maxon.net/docs/py/2024_3_0/modules/c4d.documents/index.html

## 3. Документация по `BaseDocument` и render BaseDraw

- `BaseDocument`:
  https://developers.maxon.net/docs/py/2024_3_0/modules/c4d.documents/BaseDocument/index.html

## 4. GeDialog

- `c4d.gui.GeDialog`:
  https://developers.maxon.net/docs/py/2024_3_0/modules/c4d.gui/GeDialog/index.html

## 5. CommandData

- `c4d.plugins.CommandData`:
  https://developers.maxon.net/docs/py/2024_4_0a/modules/c4d.plugins/BaseData/CommandData/index.html

## 6. Python in Cinema 4D / Plugin structure

- Python in Cinema 4D Manual:
  https://developers.maxon.net/docs/py/2023_1/manuals/introduction/python_in_c4d.html
- Python in Cinema 4D Manual (новая ветка):
  https://developers.maxon.net/docs/py/2024_4_0a/manuals/manual_py_in_c4d.html
- Plugin structure:
  https://developers.maxon.net/docs/py/2026_1_0/misc/pluginstructure.html

## 7. Threading / ограничения по контексту выполнения

- Threading Manual:
  https://developers.maxon.net/docs/py/2025_1_0/manuals/manual_threading.html

## 8. Preferences storage

- `c4d.plugins.GetWorldPluginData()` / `SetWorldPluginData()`:
  https://developers.maxon.net/docs/py/2025_0_0/modules/c4d.plugins/index.html

## 9. Render settings resource

- Render Settings resource:
  https://developers.maxon.net/docs/py/2026_0_0/cinema_resource/base_list/drendersettings.html

## 10. S24 SDK availability

- Maxon Developers Downloads:
  https://developers.maxon.net/downloads/

## 11. Release notes и понимание, что пользователи уже могут сидеть на более новых версиях

- Maxon Cinema 4D Release Notes:
  https://support.maxon.net/hc/en-us/categories/4405723856402-Release-Notes

## Что считать обязательной опорой

Во время реализации любые решения по:
- RenderDocument
- GeDialog
- CommandData
- render settings
- plugin preferences
- threading restrictions

нужно сверять по этим источникам.

Если Codex сомневается, пусть выбирает более консервативный вариант, совместимый с S24 baseline.

