# Renderline Modern Roadmap

## Product Split

Renderline now has two product lines:

- **Renderline Legacy**: the preserved S24 maintenance build in `backup_renderline_legacy_20260412_150323`.
- **Renderline**: the active primary public build for modern Cinema 4D versions.

## Legacy Compatibility Statement

Renderline Legacy should be documented conservatively:

- Minimum verified version: Cinema 4D S24.035.
- Latest verified S24 documentation target: Cinema 4D S24.111.
- Older than S24: not declared supported until separately tested.
- Redshift: best-effort only; not the main support target for the legacy build.

Reason: the project has been developed and tested against the S24 baseline, and older Cinema 4D runtime/API behavior has not been validated in this repository.

## Modern Compatibility Target

The modern public **Renderline** build targets:

- Minimum Cinema 4D: **2023.0.0+**.
- Recommended test targets: Cinema 4D 2024, 2025, and 2026.
- Python source style: keep Python 3.9-compatible syntax unless we intentionally drop S24-derived compatibility in the modern branch.

Reason: official documentation states that `c4d.Trsobject`, the Redshift Object Tag, is available from 2023.0.0. That makes Cinema 4D 2023+ the first practical baseline for reliable official Redshift Object Tag support.

## Key Changes Needed for the Modern Version

1. Use registered product metadata.

   - Product name: `Renderline`.
   - Registered associated label: `renderline`.
   - Registered Plugin ID: `1068108`.
   - Keep a separate Legacy ID if Legacy will be distributed publicly or installed side by side with Modern.

2. Make Redshift a first-class supported strategy for 2023+.

   - Keep automatic renderer strategy selection.
   - Use `c4d.Trsobject` only when present.
   - Continue resolving Redshift Object Tag parameters through runtime description/introspection, not undocumented hardcoded internal IDs.
   - Product + Shadow target behavior:
     - environment invisible to primary rays/camera;
     - environment visible to secondary rays when officially supported;
     - catcher matte behavior only when the required matte parameters are confirmed at runtime.

3. Keep Standard/Physical strategy stable.

   - Preserve current Compositing Tag workflow for Product + Shadow.
   - Preserve temporary Shadow Catcher Material assignment for catcher receiver geometry.
   - Preserve snapshot/restore behavior for tags, material tags, temporary materials, render settings, output paths, cameras, and visibility.

4. Review render settings access for 2026+.

   - `c4d.documents.RenderDocument()` remains the correct low-level render entry point for per-pass scene overrides.
   - The modern branch should keep a compatibility helper for RenderData containers if needed:
     - prefer `GetDataInstance()` where available;
     - fall back to `GetData()` only when needed for older-compatible code.

5. Modernize documentation and packaging.

   - Main README describes **Renderline** as the modern product.
   - Legacy backup README describes **Renderline Legacy** as an S24 bonus/maintenance build.
   - Keep a migration note explaining that Legacy is not the future Redshift support target.

6. Test the modern build separately.

   Required modern smoke tests:

   - Cinema 4D 2023+ Redshift with Environment Root.
   - Cinema 4D 2023+ Redshift with Environment Root and Catcher Objects.
   - Standard Camera and Redshift Camera objects under Cameras Root.
   - Redshift Product + Shadow pass where Environment Root and Catcher Objects do not cast their own shadows onto the catcher.
   - Existing Redshift Object Tag on Environment Root.
   - Existing Redshift Object Tag on Catcher Objects.
   - Plugin-created Redshift Object Tag cleanup after render.
   - Restore after finish, cancel, and exception.
   - Standard/Physical Beauty, Split for Compositing, and Product + Shadow regression tests.
   - Duplicate product/camera names and single-camera Cameras Root.

## Official Documentation Links

- Cinema 4D Python SDK S24.111:
  https://developers.maxon.net/docs/py/24_111/index.html

- Cinema 4D Python SDK 2026.1.0:
  https://developers.maxon.net/docs/py/2026_1_0/index.html

- Python SDK introduction / Python version context:
  https://developers.maxon.net/docs/py/2026_1_0/misc/introduction.html

- 2025.0 SDK change notes, including the Classic API to Cinema API naming shift:
  https://developers.maxon.net/docs/py/2025_0_0/misc/whatisnew.html

- CommandData:
  https://developers.maxon.net/docs/py/2026_1_0/modules/c4d.plugins/BaseData/CommandData/index.html

- GeDialog:
  https://developers.maxon.net/docs/py/2026_1_0/modules/c4d.gui/GeDialog/index.html

- RenderDocument and `c4d.documents`:
  https://developers.maxon.net/docs/py/2026_1_0/modules/c4d.documents/index.html

- Tag type constants, including `c4d.Trsobject` in modern documentation:
  https://developers.maxon.net/docs/py/2026_0_0/types/tags.html

- Redshift Camera object:
  https://developers.maxon.net/docs/py/2026_0_0/cinema_resource/object/orscamera.html

- Redshift Object Tag Visibility:
  https://help.maxon.net/c4d/en-us/Content/html/TRSOBJECT-REDSHIFT_OBJECT_TAB_VISIBILITY.html

- Redshift Object Tag Matte:
  https://help.maxon.net/c4d/2025/en-us/Content/html/TRSOBJECT-REDSHIFT_OBJECT_TAB_MATTE.html

- Shadow Catcher Material:
  https://developers.maxon.net/docs/py/2026_1_0/cinema_resource/material/mshadowcatcher.html

- Compositing Tag resource:
  https://developers.maxon.net/docs/cpp/2026_1_0/page_resource_tcompositing.html
