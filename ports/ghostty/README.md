# Ghostty

[Documentation](../../docs/README.md) · [Build the theme](../../docs/export.md#build-the-theme) · [Restore settings](#restore-previous-settings)

## Install the theme

Install [themes/iris-nocturne](themes/iris-nocturne) under `themes/` in the Ghostty
configuration directory. Select Iris in your Ghostty config.

```ini
theme = iris-nocturne
```

The solid theme uses the VS Code editor background (`#2C255B`) with a lavender
cursor (`#C6A9FF`) and violet selection (`#4E427F`). The current search match
is gold (`#FFD18A`) and other matches are violet (`#6B579C`). Unfocused splits
use a dark purple tint at your configured opacity. Both modes share the same
16 ANSI colors. Keep font, window, keybinding, and opacity settings in your
Ghostty config.

The optional background uses explicit overrides that remain active when
you change themes. A configuration with both resources looks like this.
Use your own configuration filename in place of `config.ghostty`.

```text
home/.config/ghostty/
├── config.ghostty
├── iris-nocturne-gradient.ghostty
├── themes/iris-nocturne
└── backgrounds/iris-nocturne-dark.png
```

## Enable the gradient

**Update the theme and gradient include together.** The include restores the
original cursor, selection, search colors and split divider over the solid
theme. The empty `unfocused-split-fill` resets the tint to Ghostty's default.
Current search matches use `#6A6196` and other matches use `#4B3E7C`.

[iris-nocturne-dark.png](../../assets/backgrounds/iris-nocturne-dark.png) is a
static rendering of Xcode 27's Neon Noir dark background. Ghostty loads the PNG
from disk, and the VS Code build embeds the same image in its stylesheet.

Only the gradient needs the PNG. Save your current background
and opacity settings. Create a `backgrounds/` directory beside your Ghostty
config. Copy `assets/backgrounds/iris-nocturne-dark.png` from the source
checkout into that directory. Copy [the gradient include](iris-nocturne-gradient.ghostty)
beside your config, then add the following settings. Remove any previous
explicit `background` and `background-image` overrides.

```ini
config-file = iris-nocturne-gradient.ghostty
background-image-fit = stretch
background-image-opacity = 1
background-image-repeat = false
background-opacity = 1
```

The opaque image covers the terminal background. `background` supplies a purple
reference color for title bars and terminal applications that query the
background; those colors may differ from the image beneath them. Title-bar
appearance depends on your Ghostty configuration.

Reload Ghostty's configuration. Existing sessions may cache queried colors, so
check a new terminal and restart the application being inspected if necessary.
Each split draws its own gradient.

## Restore previous settings

Remove the gradient `config-file` line and `background-image-*` overrides, restore your
saved background and `background-opacity`, and reload. Changing `theme` alone
leaves explicit background overrides in place. The PNG can remain on disk when
it is no longer referenced.

## Asset provenance

| Property | Value |
|---|---|
| Source | Built-in `neonNoir.darkPalette` in local Xcode 27.1 (27A9275) |
| Rendering | Native Xcode background `ShapeStyle`, rendered with SwiftUI `ImageRenderer` |
| Direction | Top `(0.5, 0)` to bottom `(0.5, 1)` |
| Top / bottom reference colors | `#2C2457` / `#002F53`, rounded to 8-bit sRGB |
| Format | 1600 × 1200, 8-bit RGB PNG, sRGB, no alpha channel |
| SHA-256 | `c7d4d28a95d0caead0ae19a05a25f15c5d86da04246a11176031ec7985648b29` |

The recipe uses primary hue/intensity `303° / 0.5` and secondary hue/intensity
`264° / 0.75`. It was resolved in the dark branch with an active context, P3,
increased background chroma, additional contrast 0, and standard display mode.
The original OKLCH endpoints are:

| Endpoint | L | C | h |
|---|---|---|---|
| Top | `0.2988362828069006` | `0.08944184059285089` | `286.5°` |
| Bottom | `0.29154759298234206` | `0.08944184059285089` | `241.5°` |

SwiftUI rendered the native `ShapeStyle` directly, preserving the recipe beyond
the rounded HEX references. The image includes no window materials, sidebar
layers, or application code.

## Update and remove

Replace the theme file and any installed gradient include and PNG together. Restore background overrides as described above, then select your previous theme before deleting the Iris file.
