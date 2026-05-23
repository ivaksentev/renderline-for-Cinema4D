# Packaging Notes

## Modern Build

Package only the active plugin folder for the modern product:

```text
renderline/
```

The plugin folder includes:

```text
renderline.pyp
res/icon.png
*.py modules
```

The plugin command name is:

```text
Renderline
```

The registered modern product Plugin ID is:

```text
1068108
```

## GitHub Release Policy

Publish only the modern public build in GitHub Releases.

Do not publish the combined Current + Legacy package as the main user-facing release asset.

Recommended GitHub release asset name:

```text
Renderline_v0.1.0-beta-modern.zip
```

Recommended archive contents:

```text
Renderline_v0.1.0-beta-modern/
  renderline/
  README_FIRST.txt
  INSTALLATION_GUIDE.txt
  COMPATIBILITY.txt
  LICENSE.txt
  CHANGELOG.md
  KNOWN_LIMITATIONS.md
```

Reason:

- the modern build is the main supported public product;
- it uses the registered public Plugin ID `1068108`;
- it avoids user confusion around the Legacy build and its development ID.

## Do Not Include in the User Plugin Folder

Do not copy these project/support folders into the user's Cinema 4D plugins directory:

```text
backup_renderline_20260411_151135/
backup_renderline_legacy_20260412_150323/
docs/
```

Do not include Python cache folders:

```text
__pycache__/
```

## Legacy Build

The S24-ready legacy build is preserved as:

```text
backup_renderline_legacy_20260412_150323/
```

Do not publish the legacy build with its current development ID if it will be distributed publicly. Register a separate Maxon Plugin ID for Legacy if it must be installable side by side with the modern Renderline build.

If Legacy is kept in the repository for archival or maintenance reasons, keep it out of the default GitHub release asset for end users.
