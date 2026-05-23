# Changelog

## 0.1.0-beta - 2026-04-12

- Added object-first batch rendering from one Cinema 4D scene.
- Added `Products Root`, `Cameras Root`, and `Output Folder` workflow.
- Added support for direct child products and direct child or single-camera camera selection.
- Added Standard Camera and Redshift Camera scanning for modern Cinema 4D builds.
- Added render modes:
  - `Beauty`
  - `Split for Compositing`
  - `Product + Shadow`
- Added Standard/Physical Product + Shadow support with Compositing Tag overrides and temporary Shadow Catcher Material assignment.
- Added Redshift Product + Shadow support through the public Redshift Object Tag API when `c4d.Trsobject` and required runtime parameters are available.
- Added Redshift environment/catcher shadow-casting suppression for Product + Shadow passes when `Casts Shadows` and `Self-Shadows` parameters are found.
- Added Render Settings preset selection.
- Added Current Renderer status display.
- Added alpha channel toggle for pass renders.
- Added `Open Output Folder`.
- Added debug keep-state option for pass inspection.
- Added scene snapshot/restore for cameras, product visibility, render output settings, temporary tags, temporary materials, and renderer-specific overrides.
- Registered modern product Plugin ID: `1068108`.
- Preserved the S24-ready build as `Renderline Legacy` backup.
