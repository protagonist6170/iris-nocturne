-- Run without a user configuration, plugins, or installed parsers.
local root = vim.fn.getcwd() .. "/ports/neovim"
vim.opt.runtimepath = { root, vim.env.VIMRUNTIME }
local name = "iris-nocturne"
assert(vim.tbl_contains(vim.fn.getcompletion(name, "color"), name))
local events = {}
vim.api.nvim_create_autocmd({ "ColorSchemePre", "ColorScheme" }, {
  pattern = name,
  callback = function(event) table.insert(events, event.event) end,
})
local function load(transparent, italic)
  events = {}
  vim.cmd.colorscheme(name)
  assert(vim.g.colors_name == name)
  assert(vim.deep_equal(events, { "ColorSchemePre", "ColorScheme" }))
  local normal = vim.api.nvim_get_hl(0, { name = "Normal", link = false })
  local comment = vim.api.nvim_get_hl(0, { name = "Comment", link = false })
  assert(transparent and normal.bg == nil or not transparent and normal.bg == 0x2C255B)
  assert((comment.italic == true) == italic)
  assert(vim.g.terminal_color_0 == require("iris_nocturne.palette").ansi[1])
  assert(#vim.api.nvim_get_autocmds({ group = "IrisNocturneSemantic", event = "LspTokenUpdate" }) == 1)
end
vim.g.terminal_color_0 = "#010203"
vim.g.terminal_color_1 = nil
load(false, true)
vim.cmd("runtime plugin/iris-nocturne.lua")
local semantic = require("iris_nocturne.semantic")
assert(semantic.active())
local iris = require("iris_nocturne")
iris.setup({ transparent = true, italic_comments = false })
load(true, false)
load(true, false)
vim.g.terminal_color_2 = "#112233"
vim.cmd.colorscheme("default")
assert(not semantic.active())
assert(vim.g.terminal_color_0 == "#010203")
assert(vim.g.terminal_color_1 == nil)
assert(vim.g.terminal_color_2 == "#112233")
iris.setup()
load(false, true)
assert(not package.loaded["config.theme"])
print("Standalone Iris loading, switching and reload passed")
