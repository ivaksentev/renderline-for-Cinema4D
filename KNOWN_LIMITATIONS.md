# Known Limitations

- Cinema 4D may be busy during each `RenderDocument()` job. The plugin updates between jobs, but a single render job is synchronous.
- `Catcher Objects` should be separate from `Environment Root` in this build. A catcher object that is the same as Environment Root or inside Environment Root is not the supported workflow yet.
- Redshift Object Tag parameters are discovered at runtime through the tag description. If a required parameter cannot be found in a specific Cinema 4D / Redshift build, Renderline logs a warning instead of guessing an undocumented ID.
- Redshift support targets Cinema 4D 2023.0.0+ where the public `c4d.Trsobject` Redshift Object Tag API is available.
- Renderline does not set render engine IDs directly. Configure Standard, Physical, Redshift, and render output settings in Cinema 4D Render Settings, then select the preset in Renderline when needed.
- The plugin does not use naming conventions to discover products or cameras. Names are only used for output filename slugs.
- Legacy S24 support is preserved separately as a backup build and is not the main target for modern Redshift support.
