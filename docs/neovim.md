# Neovim

[Documentation](README.md) · [Syntax roles](syntax.md#neovim-integration) · [Snacks lazygit](lazygit.md#neovim-and-snacks)

## Install the palette

Copy `.config/nvim/lua/iris_nocturne/palette.lua` from the
[export](export.md#build-the-theme) to `lua/iris_nocturne/palette.lua` under
your Neovim configuration directory. Load it with `require("iris_nocturne.palette")`.
It supplies shared semantic and ANSI colors plus terminal UI roles. Use
`editor_selection` for Visual mode, `editor_completion_selection` for completion
rows, `terminal_raised` for other selections on the main canvas, `terminal_selection` on
message surfaces, and `terminal_float_selection` on floating menus. Each fill
combines the VS Code selection tint with its own opaque base.

| Base | Base color | Selected color |
|---|---|---|
| `background` | `#2C255B` | `#413E7A` |
| `terminal_surface` | `#36325D` | `#49487B` |
| `terminal_float` | `#3B3664` | `#4D4C81` |

Only the palette is generated. Your local colorscheme supplies highlight groups,
plugin mappings, semantic tokens, queries, loading and transparency.

## Module layout

A local integration can use these modules and queries relative to the Neovim
configuration directory.

| File | Responsibility |
|---|---|
| `lua/iris_nocturne/palette.lua` | Generated colors, loaded with `require("iris_nocturne.palette")` |
| `lua/iris_nocturne/init.lua` | Core highlights, transparency options, and theme loading |
| `lua/iris_nocturne/integrations.lua` | Highlight mappings for enabled plugins |
| `lua/iris_nocturne/semantic.lua` | Semantic roles, theme predicate, and semantic-token callbacks |
| `after/queries/<language>/highlights.scm` | Theme-specific Tree-sitter query extensions |
| `lua/config/theme.lua` | Theme selection, lifecycle, and shared interface styles |
| `lua/plugins/themes.lua` | Plugin-manager entry points and fallback theme settings |
| `lua/plugins/noice.lua`, `lualine.lua` | Command-line, confirmation-dialog, and statusline layout and transparency |

The examples and checks use `iris-nocturne` as the theme ID, `iris_nocturne` as
the Lua namespace, `@iris_nocturne.*` for captures, and `IrisNocturne*` for
dedicated highlight groups.

A plugin manager can call the local Lua loader directly while preserving
`ColorSchemePre` and `ColorScheme` events. A local `colors/` entry point is
optional. Load a fallback such as Catppuccin through its own loader, and reuse or
clear autocommand groups when reloading to avoid duplicate callbacks.

## Semantic roles and queries

Use the [syntax roles](syntax.md) for Tree-sitter, LSP tokens, and completion
icons. Functions and methods use `function_reference` (`#8F9FFF`), including
definitions, calls, and built-ins. If your local highlight helper maps palette
roles to Blink kinds, include these entries:

```lua
local kinds = {
  function_reference = "Method Function",
  ["function"] = "Event",
  -- Keep the existing mappings for other kinds.
}
```

This is a local helper convention, not a native Blink option. Keep other kinds
and completion text styles in your existing mappings. Constructors use the type
color, macros the preprocessor color, and decorators the decorator color.

Queries under `after/queries/` extend the installed runtime. Capture JSON
`(null)` and YAML `(null_scalar)` as `@iris_nocturne.literal`, the same capture
used for Python `None` and C++ `nullptr`. Use `; extends` and gate theme-specific
captures with `#iris-nocturne?`. Register the predicate even when starting with a
fallback theme. On a theme switch, refresh semantic overrides and invalidate
theme-specific captures. The predicate and lifecycle handling are local code
that you must supply.

Neovim documents the [query extension modeline](https://neovim.io/doc/user/treesitter/#treesitter-query-modeline-extends)
and the [`runtimepath` search order](https://neovim.io/doc/user/options/#'runtimepath').

## Transparency and fallback themes

Set transparency in local highlight and plugin configuration. Text areas,
statuslines and Noice message splits can inherit the terminal background.
Use `terminal_input` for command prompts and `terminal_float` for completion
menus and documentation. Give selections, search matches and diffs opaque fills.
Clear only the background when retaining a title's text style.

The following mappings show the surface choices used by the local integration.
Apply them after loading Iris, and again when it is reloaded. `Normal` should
already be defined by the local theme, with no background in transparent mode:

```lua
local c = require("iris_nocturne.palette")
vim.api.nvim_set_hl(0, "NormalFloat", { fg = c.foreground, bg = c.terminal_float })
vim.api.nvim_set_hl(0, "FloatBorder", { fg = c.terminal_border, bg = c.terminal_float })
vim.api.nvim_set_hl(0, "NoiceSplit", { link = "Normal" })
```

Noice maps its message and command-output splits to `NoiceSplit`; without an
override, it links that group to `NormalFloat`. Linking it to `Normal` makes
splits follow the normal window in both transparent and solid modes. Other
Noice popup views can retain `NormalFloat` as an opaque surface. FzfLua and
completion documentation can likewise use `NormalFloat` for their content and
previews. Use `editor_reference_text` for unclassified occurrences,
`terminal_reference` and `terminal_reference_write` for LSP reads and writes,
`terminal_inactive` for inactive buffer labels, and
`editor_current_line` for `CursorLine` to match the VS Code current-line highlight.

Use `editor_find_match` with `editor_emphasis_text` for `Search`, and
`editor_find_current` with `background` as the text color for `CurSearch`.
Link `IncSearch` to `CurSearch` and `Substitute` to `Search`. In the existing
`TextYankPost` callback pass `{ higroup = "Search" }` to the yank highlighter
so copying a block doesn't flash gold. Use `editor_bracket_match` with bold
`editor_emphasis_text` for `MatchParen` and the three `editor_diff_*_emphasis`
roles for changed characters in diff previews.

Shared UI mappings can keep layouts consistent with a fallback such as
Catppuccin. Let each theme load its own highlights, and check both after
switching or reloading.

## Verify the integration

Run the [isolated Neovim checks](validation.md#neovim-integration) with a copy
of your configuration and installed parser and query runtimes. The Python
suite covers palette generation. The Lua check exercises your local mappings.
