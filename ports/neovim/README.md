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
