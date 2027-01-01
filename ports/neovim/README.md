# Iris Nocturne for Neovim

Copy this entire directory to a local plugin directory, for example
`~/.local/share/nvim/iris-nocturne`. Put that directory on the runtime path
before selecting the theme. No build or plugin manager is needed.

```lua
vim.opt.runtimepath:prepend(vim.fn.stdpath("data") .. "/iris-nocturne")
vim.cmd.colorscheme("iris-nocturne")
```

With lazy.nvim, use the local path to the copied directory or to
`ports/neovim` in your checkout. The repository root is not the plugin.

```lua
{
  dir = vim.fn.stdpath("data") .. "/iris-nocturne",
  lazy = false,
  priority = 1000,
  config = function()
    vim.cmd.colorscheme("iris-nocturne")
  end,
}
```

## Configuration

The default is a solid background with italic comments. Existing setups can
call `require("iris_nocturne").setup({ transparent = true, italic_comments = false })`
before selecting the theme. Calling `setup()`
without options resets the defaults. The palette is available through
`require("iris_nocturne.palette")`.

### Optional UI integrations

Choose these independently in `setup()`. Omitting them preserves the native
float, cursor line and winbar defaults.

```lua
require("iris_nocturne").setup({
  transparent = true,
  float_style = "editor",
  cursorline = "raised",
  winbar = true,
})
```

* `float_style = "editor"` matches common tool windows to `Normal` while
  keeping native `NormalFloat` intact. Use `MenuFloatTitle`, `ToolFloatBorder`
  and `DocScrollThumb` in your own window mappings. FzfLua can set
  `opts.hls = require("iris_nocturne.fzf").editor_highlights()`.
* `cursorline = "raised"` uses the same role as the Yazi current row.
* `winbar = true` styles Dropbar paths, winbars and split labels. The label
  groups are `SplitMark`, `SplitFile`, `SplitQuiet`, `SplitEdit`,
  `SplitInactiveLine` and `SplitInactiveNumber`.

The adapters below are opt-in. They supply styles for your own plugin options
and do not load or configure the plugins.

For a single integration point, call `local ui = require("iris_nocturne").ui()`
after `setup()`. This returns `bufferline`, `lualine`, `dashboard`, `picker`,
`picker_hls`, `yank`, `ruler` and `windows`. With `float_style = "editor"`,
`ui.windows` includes the border, title, scroll thumb and plugin-specific
window mappings. With `winbar = true`, `ui.windows.split` supplies label groups.
Calling `ui()` with both options disabled registers no window links.
Once requested, each set of fallback links remains available after
colorscheme changes for plugins that cache the names. Existing highlight
definitions take precedence.

```lua
bufferline_opts.highlights = require("iris_nocturne.bufferline").highlights
local line = require("iris_nocturne.lualine")
lualine_opts.options.theme = line.theme
local branch = { "branch", color = line.component("branch") }
local logo = require("iris_nocturne.dashboard")
logo.register(height, Snacks.util.blend)
local highlight = logo.group(height, row)
```

Lualine component callbacks accept `mode`, `branch`, `modified`, `readonly`,
`location`, `location_icon`, `scroll`, `context` or a palette role.
Use `IrisNocturneYank` for the post-yank flash.
Register each dashboard height once. Rows start at one.

## References and guides

LSP reads use a blue background and underline. Writes use teal. Both preserve
syntax colors. Servers that report only text references keep the plain
background. While Iris is active, diagnostic underlines take priority over
document highlights so that errors and warnings retain their colored curls.
Switching themes restores the previous diagnostic priority unless it changed
after Iris loaded.

`CursorLine` defaults to `terminal_current_line` independently of VS Code and
TextMate. Snacks uses `SnacksIndent` and `SnacksIndentScope` for nested
blocks. For virt-column.nvim, set `highlight = "VirtColumn"`. Configurations
that highlight the ruler on the cursor line can use `VirtColumnCursorLine`.
Both groups set only the foreground, leaving the line background visible.

With nvim-treesitter-context, pinned lines follow the editor background.
The last pinned line and its line number share a `terminal_border`
(`#6E6A92`) underline that preserves syntax colors.

## FzfLua

Iris supplies missing `hl`, `hl+` and `bg+` defaults in `vim.g.fzf_colors`.
Switching themes removes only the entries that Iris supplied and that still
have their original values. The [shell picker](../fzf/README.md) and FzfLua
use blue matches and lavender matches on the current row.

For Tree-sitter results, history and highlight pickers, merge the following
options into your existing FzfLua setup. They replace the built-in reverse
video for matches while keeping syntax highlighting and automatic UI colors.

```lua
local opts = require("iris_nocturne.fzf").options()
require("fzf-lua").setup(opts)
```

Floating borders use `terminal_float_border` (`#5D6D9A`). Split dividers
and the picker separator use `terminal_border` (`#6E6A92`).

## Semantic roles and queries

The theme includes highlight groups for optional plugins, LSP semantic tokens
and Tree-sitter query extensions for C++, JSON, Markdown, Python, Rust, TOML
and YAML. Install matching parsers and upstream queries for languages you use.
Load the runtime at startup so the predicate is available even if Iris is
selected later. Its captures and LSP adjustments only apply while Iris is active.
See the [syntax guide](../../docs/syntax.md#neovim-integration).

## Update and remove

Replace the entire plugin directory and restart Neovim to update queries.
To switch back, select another colorscheme, remove the startup reference and
restart before deleting the directory. Keep layouts and plugin choices in
your own config. Plugin mappings include adaptations from
[Catppuccin](../../licenses/catppuccin-LICENSE).
