# Application setup

[Documentation](README.md) · [Build and install](export.md) · [Visual review](validation.md#visual-review)

Paths are relative to the export root. Copy commands assume `dist/`. Keep
layouts, keybindings and personal settings in the application's configuration.
For tools with their own guide, use the [application table](README.md#application-setup).

## bat

Install `.config/bat/themes/iris-nocturne.tmTheme` in bat's theme directory.
After installation and on each update, rebuild the cache.

```sh
bat cache --build
```

Select `--theme="iris-nocturne"` in your bat configuration or use
`bat --theme=iris-nocturne` for a single invocation. The filename registers
the ID `iris-nocturne`. The display name inside the file is `Iris Nocturne`.
[delta](#delta) uses the same ID for its `syntax-theme`.

## delta

[Install bat's theme and rebuild its cache](#bat) first. Then include
`.config/git/themes/iris-nocturne.gitconfig` from your Git configuration and set
`delta.features` to `iris-nocturne`. Resolve the include path relative to your
actual Git configuration layout.

Context lines and hunk headers inherit the background. Added and deleted lines
use the terminal diff colors, with bold word emphasis. Grep uses a violet range
fill and a separate match color. Blame groups whole lines by commit using
`#36325D`, `#3C3C69`, and `#453865`. The colors repeat when more than three
commits are displayed. Keep paging and feature selection in your Git config.

## Yazi

Install `.config/yazi/flavors/iris-nocturne.yazi/`, including both `flavor.toml`
and `tmtheme.xml`, under `flavors/` in the Yazi configuration directory. Select
it in `theme.toml`:

```toml
[flavor]
dark = "iris-nocturne"
light = "iris-nocturne"
```

Custom statusline Lua remains in your Yazi config.

### File icons

Ordinary directories keep the Codicons folder glyph in `type` blue (`#9CBFFF`);
the generic hovered-directory rule uses an open folder. Special directories use
purpose symbols: code for `src`, a beaker for `tests`, a book for `docs`, a package
for dependencies, and tools for build outputs. Named directory icons keep their
purpose symbol when hovered. All glyphs come from the user's Nerd Font; no font
assets are bundled.

[Shared purpose rules](cli-adapters.md#icon-mapping-and-consumer-limits)
override the base language mappings. Yazi-only globs cover families such as
`.env.*`, `README.*` and `Dockerfile.*`. Globs precede directory names,
file names, extensions and generic conditions. The supplied globs match files
only. Names are normalized to lowercase. Layout, filename colors and
file-state rules are separate from icon selection.

### Flavor styles and statusline API

File-type matchers follow the retained Catppuccin rules and order. Read, write,
and execute permissions use `warning`, `error`, and `added`; images, media,
archives, and documents use `preprocessor`, `warning`, `constant`, and `added`.
The current row and parent row set only their backgrounds, preserving filename
colors. Current rows and active tabs use `terminal_raised`. Parent rows and
inactive tabs use `terminal_inactive` (`#37316A`). The optional Git plugin reads
`[git]` for file status colors, including blue modifications and yellow untracked files.

Custom statusline code on Yazi 26.9 can read the generated
`[iris-nocturne-status]` section as `th.iris_nocturne_status` at render time:

| Style | Palette role |
|---|---|
| `normal` | `type` |
| `select` | `keyword` |
| `unset`, `modified` | `string` |
| `text` | `muted` |
| `divider` | `subtle` |
| `accent` | `member` |
| `selected` | `keyword` |
| `copied` | `added` |
| `cut` | `deleted` |

Every custom style sets `bg = "reset"`; the three mode styles are bold. Apply
`normal` to both the Normal icon and `N` in a custom statusline. Native
`mode.normal_main` uses the same blue.

Read `th` again after a theme switch rather than caching its child tables. Your
Lua code supplies the layout and fallback styles for other flavors.

## btop

Install `.config/btop/themes/iris-nocturne.theme` under `themes/` in the btop
configuration directory and select `color_theme = "iris-nocturne"`. Keep panel
layout, transparency, and save-on-exit settings in your btop config. Meters
use `terminal_surface` (`#36325D`), and selected or followed process rows use
`terminal_raised` (`#413E7A`). Set `theme_background = false` in btop's config
to let its main area inherit the terminal background.

## Starship

The generator maintains `[palettes.iris-nocturne]` inside `.config/starship.toml`.
After merging the block, select it at the top level:

```toml
palette = "iris-nocturne"
```

The generator leaves the selector, prompt layout, modules, and other palettes
unchanged. Set the Git status module's modified style to `changed` and its
untracked style to `warning` to match the file tools. The `teal` alias uses
`hint` in both Starship and Herdr. See the [managed-block workflow](export.md#merging-configuration-blocks).

## Herdr

The generator [merges 19 color overrides](export.md#merging-configuration-blocks)
in `[theme.custom]` inside `.config/herdr/config.toml`. Keep the built-in base theme and behavioral settings
in your configuration. For example, use `name = "catppuccin"` under `[theme]` as
the base; `iris-nocturne` is not a built-in Herdr theme name.

The sidebar inherits the terminal background through `sidebar_bg = "reset"`.
Active rows, selections, menus, and other panels keep distinct backgrounds.

Herdr and Claude Code use the shared terminal surface roles, which complement
the terminal gradient. Neovim, fzf, lazygit, Yazi, and btop also use these roles
for selected rows, panels, or tabs. Delta uses `terminal_surface` and two
additional colors for its blame groups.

| Herdr token | Role and use |
|---|---|
| `panel_bg` | `terminal_float` (`#3B3664`) for menus and popups |
| `active_row_bg` | `terminal_raised` (`#413E7A`): active row |
| `surface_dim` | `terminal_surface` (`#36325D`): matches Claude Code message surfaces |
| `surface0` | `terminal_raised` (`#413E7A`): local control emphasis |
| `selection_bg` | `terminal_selection` (`#49487B`): keyboard navigation selection |
| `surface1` | `terminal_border` (`#6E6A92`): stronger surface layer |
| `overlay0` | `comment` (`#ADB4CE`): secondary labels and separators |

Field definitions follow the [Herdr v0.9.5 source](https://github.com/herdrdev/herdr/blob/v0.9.5/src/app/state.rs).

### Disable custom overrides

Selecting a built-in theme in Herdr leaves custom overrides in place. To return
to the built-in palette, keep the generated block markers and comment out the
entire `[theme.custom]` table, including every color key. The generator preserves
this disabled state, updates colors inside the comments, and supports `--check`.

Remove the leading `# ` from each line in the block to re-enable it. A commented
table header with uncommented keys is rejected because it can change which TOML
table owns those keys.

## Codex CLI

The integration targets version `0.163.0`. Install the TextMate file:

```sh
mkdir -p "${CODEX_HOME:-$HOME/.codex}/themes"
cp dist/.codex/themes/iris-nocturne.tmTheme \
  "${CODEX_HOME:-$HOME/.codex}/themes/iris-nocturne.tmTheme"
```

Run `/theme` and select `iris-nocturne` (the file's display name is
`Iris Nocturne`). The picker previews the theme and saves the selection to
`tui.theme` in `$CODEX_HOME/config.toml`. Choose your previous theme through the
same picker to switch back; the custom file can stay.

The theme styles Markdown code blocks and file diffs, as described in the
[Codex documentation](https://learn.chatgpt.com/docs/cli-customization#syntax-highlighting-and-themes).
Other interface colors remain under terminal and CLI control. Use a true-color
terminal for exact HEX colors.

## Claude Code CLI

The theme format targets version `2.1.304`; message background fields target
`2.1.306`. Install the native JSON file:

```sh
mkdir -p ~/.claude/themes
cp dist/.claude/themes/iris-nocturne.json \
  ~/.claude/themes/iris-nocturne.json
```

If `~/.claude/themes` did not exist when Claude Code started, restart once after
installation. Run `/theme` and choose `Iris Nocturne`; the saved ID is
`custom:iris-nocturne`. Subsequent file edits reload automatically. Use `/theme`
to switch back to your previous theme.

The JSON inherits `base: "dark"` and overrides 41 official tokens:

| Claude Code token | Palette mapping |
|---|---|
| `claude`, `permission`, `briefLabelClaude`, `rate_limit_fill` | `accent` |
| `text`, `inactiveShimmer` | `foreground` |
| `inverseText` | `background`: text on colored badges |
| `diffAddedDimmed`, `diffRemovedDimmed` | `terminal_surface` (`#36325D`) |
| `inactive`, `subtle` | `muted`, `comment` (`#ADB4CE`), respectively |
| `suggestion`, `ide`, `briefLabelYou` | `member` |
| `remember`, `merged`, `effortUltra` | `keyword` |
| `success`, `autoAccept` | `added` |
| `error` | `error` |
| `warning` | `warning` |
| `bashBorder` | `keyword` |
| `promptBorder` | `terminal_border` (`#6E6A92`) |
| `rate_limit_empty` | `terminal_surface` |
| `planMode`, `fastMode` | `preprocessor`, `string`, respectively |
| `diffAdded`, `diffRemoved` | `terminal_diff_add`, `terminal_diff_delete`, respectively |
| `diffAddedWord`, `diffRemovedWord` | `terminal_diff_add_emphasis`, `terminal_diff_delete_emphasis`, respectively |
| `userMessageBackground`, `bashMessageBackgroundColor`, `memoryBackgroundColor`, `composerSidebarBackground` | `terminal_surface` (`#36325D`) |
| `userMessageBackgroundHover`, `selectionBg` | `terminal_surface_hover` (`#433E6D`), `terminal_selection` (`#49487B`), respectively |
| `claudeShimmer`, `permissionShimmer`, `promptBorderShimmer`, `fastModeShimmer` | `keyword` |
| `warningShimmer` | ANSI bright yellow (`ansi[11]`) |

Unspecified tokens inherit from `dark`. Some backgrounds and selections appear
only in fullscreen mode. This export uses UI tokens, not TextMate syntax scopes;
see the [Claude Code documentation](https://code.claude.com/docs/en/terminal-config#create-a-custom-theme)
for the format and loading behavior.
