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
