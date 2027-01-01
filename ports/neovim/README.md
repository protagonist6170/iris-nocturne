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
before selecting the theme to customize these two options. Calling `setup()`
without options resets the defaults. The palette is available through
`require("iris_nocturne.palette")`.

## References and guides

LSP reads use a blue background and underline. Writes use teal. Both preserve
syntax colors. Servers that report only text references keep the plain
background. While Iris is active, diagnostic underlines take priority over
document highlights so that errors and warnings retain their colored curls.
Switching themes restores the previous diagnostic priority unless it changed
after Iris loaded.

`CursorLine` uses `terminal_current_line` independently of VS Code and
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
