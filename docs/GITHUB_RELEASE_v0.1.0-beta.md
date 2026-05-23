# Renderline v0.1.0-beta

Modern public build for Cinema 4D 2023.0.0+.

## What is included

- object-first batch rendering from one Cinema 4D scene;
- `Products Root`, `Cameras Root`, and `Output Folder` workflow;
- direct-child product scanning and direct-child or single-camera camera selection;
- render modes:
  - `Beauty`
  - `Split for Compositing`
  - `Product + Shadow`
- Standard/Physical Product + Shadow support through Compositing Tag overrides and temporary Shadow Catcher Material assignment;
- Redshift Product + Shadow support through the public Redshift Object Tag API when `c4d.Trsobject` and required runtime parameters are available;
- Render Settings preset selection;
- current renderer status display;
- scene snapshot/restore for cameras, product visibility, render output settings, temporary tags, temporary materials, and renderer-specific overrides.

## Compatibility

- target: Cinema 4D 2023.0.0+;
- renderer workflows: Standard, Physical, and Redshift;
- plugin name: `Renderline`;
- plugin ID: `1068108`.

## Installation

1. Close Cinema 4D.
2. Copy the `renderline` folder from this release package into your Cinema 4D `plugins` directory.
3. Restart Cinema 4D.
4. Open the command named `Renderline`.

## Notes

- This GitHub release publishes only the modern Renderline build.
- The legacy S24 maintenance line is not included in the default user-facing release asset.
- License: Renderline Custom License.
- Configure render engine and output-related settings in Cinema 4D Render Settings first, then select the preset in Renderline if needed.

## Known limitations

- Cinema 4D may be busy during each `RenderDocument()` job.
- `Catcher Objects` should be separate from `Environment Root` in this build.
- Redshift Object Tag parameters are resolved at runtime; if required parameters are unavailable in a specific Cinema 4D / Redshift build, Renderline logs a warning instead of guessing undocumented IDs.
