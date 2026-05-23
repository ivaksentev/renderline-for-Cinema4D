# Renderline

Renderline is a Cinema 4D Python plugin for batch product rendering from one scene.

## Modern Target

- Primary product line: **Renderline**.
- Minimum modern target: Cinema 4D 2023.0.0+.
- Recommended test targets: current Cinema 4D / Redshift releases plus Cinema 4D 2024 and 2025 where available.
- Implementation type: Python CommandData plugin with GeDialog UI.
- Dependencies: no external dependencies.

The previous S24-ready build has been preserved as a separate Legacy backup. The active codebase is now the modern Renderline line and uses the registered product Plugin ID `1068108`.

## What It Does

- Uses a user-selected `Products Root`.
- Treats only first-level children of `Products Root` as products.
- Uses a user-selected `Cameras Root`.
- Treats a single standard/Redshift camera in `Cameras Root` as one batch camera, or treats first-level standard/Redshift camera children of a container as batch cameras.
- Builds an object-first render queue:

```text
Product 01 -> Camera A, Camera B, Camera C
Product 02 -> Camera A, Camera B, Camera C
```

- Switches only first-level product root visibility.
- Uses object names only for safe output file names.
- Rewrites the output path for each render job.
- Supports optional Render Settings preset selection from the current document.
- Supports render modes built from explicit render passes: Beauty, Split for Compositing, and Product + Shadow.
- Shows the currently detected renderer as Standard, Physical, Redshift, or Unknown.
- Includes a minimal release icon for the Cinema 4D command UI.
- Supports Standard/Physical product-shadow pass handling through Compositing Tag overrides and temporary Shadow Catcher Material assignment.
- Supports Redshift product-shadow pass handling through the public Redshift Object Tag API when `c4d.Trsobject` and the required tag parameters are available at runtime.
- Restores scene state after completion, stop, or error.
- Writes `renderline_log.txt` to the output folder after a batch.

## Install

Copy the `renderline` folder into the Cinema 4D plugins directory, then restart Cinema 4D.

The plugin command is named `Renderline`.

## Quick Use

1. Open the Renderline command in Cinema 4D.
2. Drag a scene object into `Products Root`.
3. Drag a scene object into `Cameras Root`.
4. Choose `Output Folder`.
5. Choose folder mode, overwrite mode, image format, Render Mode, and optionally a Render Settings preset.
6. Set `Environment Root` for Split for Compositing and `Catcher Objects` when a Product + Shadow pass needs a shadow catcher.
7. Click `Scan & Build`.
8. Click `Render`.

Use `Open Output Folder` to create and open the output directory from the plugin window.

## Render Settings

The `Render Settings` dropdown is optional.

- `Use Active Render Settings` keeps the document's current active render settings.
- Any listed preset switches to that `RenderData` entry for the batch.

Renderline does not set render engine IDs directly. For Physical, Standard, Redshift, or custom setups, create and configure Render Settings in Cinema 4D first, then select that preset in Renderline.

## Scene Requirements

- Products and cameras are discovered from hierarchy, not naming conventions.
- Product names and camera names are used only for output slugs.
- Non-camera first-level children under `Cameras Root` are skipped and reported as warnings.
- Standard Cinema 4D Camera objects and Redshift Camera objects are accepted as batch cameras when the corresponding public `c4d` object type symbols are available in the runtime.
- Nested objects inside a product are not scanned as separate products.

## Render Modes

Renderline uses three base pass types:

- `Beauty`: product, environment, and catcher render as the normal scene.
- `Environment`: products are hidden; environment and catcher render as the normal scene.
- `Product + Shadow`: product is visible; environment and catcher are prepared by the active renderer strategy for a compositing shadow pass.

The `Render Mode` dropdown maps to passes as follows:

- `Beauty`: Beauty.
- `Split for Compositing`: Environment, Product + Shadow.
- `Product + Shadow`: Product + Shadow.

Environment pass output uses:

```text
{output}/_environment/environment__{camera_slug}__env.{ext}
```

Beauty pass output uses:

```text
{output}/{product_slug}/{camera_slug}__beauty.{ext}
```

Product + Shadow pass output uses:

```text
{output}/{product_slug}/{camera_slug}__prodshadow.{ext}
```

## Standard / Physical Strategy

For Standard/Physical mode, Renderline applies temporary Compositing Tag overrides to the Environment Root during Product + Shadow passes:

- `Cast Shadows`, `Receive Shadows`, `Seen by Camera`, `Seen by Rays`, `Seen by GI`, `Seen by Transparency`, `Seen by Refraction`, `Seen by Reflection`, `Seen by AO`, `Compositing Background`, and `Compositing Background for HDR Maps` are disabled.

If `Catcher Objects` is set, Renderline applies a temporary Standard/Physical Shadow Catcher Material to detected catcher receiver geometry during Product + Shadow passes. No shadow-catcher material is applied during Beauty or Environment passes. Existing material tags are left in place; Renderline adds temporary material tags as the last material tags on receiver objects and removes only those temporary tags after the pass.

In the current build, keep `Catcher Objects` separate from `Environment Root`. A catcher object that is the same as Environment Root or inside Environment Root is not the supported workflow yet.

## Redshift Strategy

For Cinema 4D 2023+ Redshift setups, Renderline automatically uses the public Redshift Object Tag API when available. During Product + Shadow passes it applies temporary Redshift Object Tag overrides to the Environment Root:

- visibility override is enabled when the parameter is found.
- `Primary Ray Visible` is disabled.
- `Secondary Ray Visible` is enabled.
- `Casts Shadows` and `Self-Shadows` are disabled when those parameters are found, so environment objects do not add their own shadows to the catcher pass.

When `Catcher Objects` is set, Renderline tries to apply temporary Redshift matte settings discovered from the tag description, including matte override, matte `Enable`, shadow `Enable`, `Show Background`, `Apply to Secondary Rays`, and `Affects Alpha` when those parameters are available.

For Redshift Product + Shadow passes, Renderline also tries to disable `Casts Shadows` and `Self-Shadows` on Catcher Objects, while keeping the matte/shadow catcher behavior active. If those parameters cannot be found at runtime, Renderline logs a warning instead of guessing IDs.

No separate Redshift UI is exposed. If Redshift support or required parameters cannot be detected safely at runtime, Renderline keeps the Standard/Physical strategy and logs warnings instead of using undocumented IDs.

## Diagnostics

`Enable Alpha Channel for Pass Renders` temporarily controls Cinema 4D's `RDATA_ALPHACHANNEL` render setting for compositing-oriented render modes, then restores the original value after the batch.

`Debug: keep scene in final pass state` disables restore after the batch and leaves temporary tags and materials from the last executed pass in the scene for inspection. The render log includes `Debug keep state enabled: scene left in final pass state` when this diagnostic mode is active.

During each `RenderDocument()` job, Cinema 4D can be busy until that job finishes. The batch still advances job by job, and scene state is restored after completion, stop, or error unless debug keep-state mode is enabled.

## Release Notes

- Changelog: `CHANGELOG.md`
- Known limitations: `KNOWN_LIMITATIONS.md`
- Packaging notes: `docs/PACKAGING.md`
- Plugin ID notes: `docs/PLUGIN_IDS.md`

## License

This repository is distributed under the Renderline Custom License. See `LICENSE`.

## Legacy Build

Renderline Legacy has been preserved as a backup for the S24-ready line. See `docs/PLUGIN_IDS.md` and `docs/RENDERLINE_MODERN_ROADMAP.md` for the product split and ID notes.
