# Архитектура и модули

## Предлагаемая структура проекта

```text
batch_product_render/
  batch_product_render.pyp
  ids.py
  constants.py
  models.py
  scanner.py
  naming.py
  queue_builder.py
  state_snapshot.py
  renderer.py
  prefs.py
  dialog.py
  logutil.py
```

## Ответственность модулей

### batch_product_render.pyp

Точка входа.

Задачи:
- регистрация CommandData plugin;
- создание и открытие диалога;
- подключение Plugin ID;
- базовый bootstrapping.

### ids.py

Все ID:
- plugin ID placeholder;
- ID контролов диалога;
- ID команд;
- ID таймера, если понадобится.

### constants.py

Статические значения:
- режимы overwrite;
- режимы folder layout;
- дефолтные расширения;
- fallback-имена;
- строки статусов.

### models.py

Структуры данных:
- ProductItem
- CameraItem
- RenderJob
- ScanResult
- BatchStats

Лучше делать через обычные классы/dataclass только если это не ломает baseline S24. Если есть сомнение — использовать простые классы.

### scanner.py

Задачи:
- получить direct children от `Products Root`;
- получить direct children от `Cameras Root`;
- провалидировать найденные элементы;
- вернуть ScanResult.

### naming.py

Задачи:
- slugify display name;
- fallback для пустых имен;
- разрешение коллизий;
- построение output path.

### queue_builder.py

Задачи:
- построить object-first очередь;
- собрать `RenderJob` для всех product/camera комбинаций;
- учитывать настройки overwrite/folder mode.

### state_snapshot.py

Задачи:
- считать исходную видимость products первого уровня;
- считать исходную render camera;
- считать исходные render settings;
- восстановить их после рендера.

### renderer.py

Задачи:
- запустить последовательное исполнение очереди;
- перед каждым job:
  - показать нужный product root
  - скрыть остальные product roots
  - переключить камеру
  - задать output path
- вызвать `RenderDocument()`;
- получить результат;
- записать лог;
- перейти к следующему job.

### prefs.py

Задачи:
- загрузка настроек через `GetWorldPluginData()`;
- сохранение настроек через `SetWorldPluginData()`.

### dialog.py

Задачи:
- UI GeDialog;
- кнопки Scan / Build Queue / Render / Stop;
- отображение результатов scan;
- отображение статуса текущего рендера;
- пользовательские настройки.

### logutil.py

Задачи:
- формировать текстовый лог batch-сессии;
- при желании писать log-файл в output directory.

## Жизненный цикл MVP

1. Пользователь открывает окно плагина.
2. Указывает `Products Root`, `Cameras Root`, `Output Folder`.
3. Нажимает `Scan`.
4. Плагин показывает найденные products/cameras и warnings.
5. Нажимает `Build Queue`.
6. Плагин считает общее число jobs.
7. Нажимает `Render`.
8. Плагин делает snapshot сцены.
9. Последовательно исполняет jobs.
10. По завершении или стопе делает restore.
11. Показывает итоговый summary.

## Важные технические замечания

- Все изменения сцены производить только в безопасном контексте command/dialog plugin.
- Не делать глубокую зависимость между dialog и renderer.
- Renderer должен быть максимально отделен от UI.
- Scanner не должен ничего менять в сцене.
- State snapshot должен быть независим от UI.

