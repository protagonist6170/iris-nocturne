# Yazi

Install [iris-nocturne.yazi/](iris-nocturne.yazi/), including both `flavor.toml`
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

[Shared purpose rules](../../docs/cli-adapters.md#icon-mapping-and-consumer-limits)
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
colors. Current rows, active tabs and menu selections share `terminal_raised`
(`#2F3768`), including the picker, completions, tasks and help. Parent rows
and inactive tabs use `terminal_inactive` (`#37316A`). The optional Git plugin reads
`[git]` for file status colors, including blue modifications and yellow untracked files.

Pane dividers keep `terminal_border` (`#6E6A92`). Menus, confirmation prompts,
tasks and help use `terminal_float_border` (`#5D6D9A`). The input border keeps
the focus accent.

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

The inline `check_marked` and `check_selected` styles use bold `accent` and
`keyword` respectively and leave the row background intact. Status bar
styles set `bg = "reset"` and the three mode styles are bold. Apply
`normal` to both the Normal icon and `N` in a custom statusline. Native
`mode.normal_main` uses the same blue.

Read `th` again after a theme switch rather than caching its child tables. Your
Lua code supplies the layout and fallback styles for other flavors.

## Updates and removal

Copy the complete flavor directory again to update. Clear or restore both flavor selectors before deleting the directory. Reload Yazi after each change.
