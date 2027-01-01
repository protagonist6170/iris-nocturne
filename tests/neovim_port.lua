-- Run without a user configuration, plugins, or installed parsers.
local root = vim.fn.getcwd() .. "/ports/neovim"
vim.opt.runtimepath = { root, vim.env.VIMRUNTIME }
local name = "iris-nocturne"
local priorities = vim.hl.priorities
local original_priority = priorities.diagnostics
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
  local function hl(group)
    return vim.api.nvim_get_hl(0, { name = group, link = false })
  end
  assert(hl("CursorLine").bg == 0x2A3A68)
  assert(hl("CursorLineNr").bold and hl("CursorLineNr").fg == 0x9DA9FF)
  assert(hl("LineNr").fg == 0x929FC1 and hl("Whitespace").fg == 0x42517B)
  for group, color in pairs({
    SnacksIndent = 0x404870, SnacksIndentScope = 0x6674AA,
    VirtColumn = 0x39466D, VirtColumnCursorLine = 0x60759D,
  }) do
    assert(hl(group).fg == color and not hl(group).bg, group)
  end
  local text = hl("LspReferenceText")
  assert(text.bg == 0x343568 and not text.underline and not text.fg)
  for group, colors in pairs({
    LspReferenceRead = { 0x2A3E6F, 0x648BC5 },
    LspReferenceWrite = { 0x1D4860, 0x57A0A3 },
  }) do
    local ref = hl(group)
    assert(ref.bg == colors[1] and ref.sp == colors[2], group)
    assert(ref.underline and not ref.fg, group)
  end
  assert(hl("DiagnosticUnderlineError").undercurl)
  assert(priorities.diagnostics > priorities.user)
  for _, group in ipairs({
    "FloatBorder", "BlinkCmpMenuBorder", "FzfLuaBorder", "FzfLuaPreviewBorder",
    "NoiceConfirmBorder", "WhichKeyBorder", "SnacksNotifierBorderDebug",
  }) do
    assert(hl(group).fg == 0x5D6D9A, group)
  end
  for _, group in ipairs({ "WinSeparator", "NeoTreeWinSeparator", "FzfLuaFzfSeparator" }) do
    assert(hl(group).fg == 0x6E6A92, group)
  end
  assert(hl("TreesitterContext").bg == normal.bg)
  assert(hl("TreesitterContextLineNumber").fg == hl("LineNr").fg)
  for _, group in ipairs({ "TreesitterContextBottom", "TreesitterContextLineNumberBottom" }) do
    local rule = hl(group)
    assert(rule.underline and rule.sp == 0x6E6A92, group)
    assert(not rule.fg and not rule.bg, group)
  end
  local fzf = vim.g.fzf_colors
  assert(hl(fzf.hl[2]).fg == 0x9DA9FF)
  assert(hl(fzf["hl+"][2]).fg == 0xD2B5FF)
  assert(hl(fzf["bg+"][2]).bg == 0x2F3768)
  for _, group in ipairs({
    "PmenuSel", "PmenuMatchSel", "BlinkCmpMenuSelection",
    "BlinkCmpDocCursorLine", "NoicePopupmenuSelected",
  }) do
    assert(hl(group).bg == 0x2F3768, group)
  end
  assert(hl("Visual").bg == 0x3F499D)
  assert(hl("BlinkCmpLabelMatch").fg == 0xE1D6FF)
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
assert(priorities.diagnostics == original_priority)
assert(vim.g.fzf_colors == nil)
assert(not semantic.active())
assert(vim.g.terminal_color_0 == "#010203")
assert(vim.g.terminal_color_1 == nil)
assert(vim.g.terminal_color_2 == "#112233")
iris.setup()
priorities.diagnostics = priorities.user + 10
load(false, true)
assert(priorities.diagnostics == priorities.user + 10)
vim.cmd.colorscheme("default")
assert(priorities.diagnostics == priorities.user + 10)
priorities.diagnostics = original_priority
vim.g.fzf_colors = { hl = { "fg", "Search" }, gutter = "-1" }
vim.cmd.colorscheme(name)
assert(vim.g.fzf_colors.hl[2] == "Search")
assert(vim.g.fzf_colors["hl+"][2] == "FzfLuaFzfMatchSelected")
local edited = vim.g.fzf_colors
edited["bg+"] = { "bg", "Visual" }
vim.g.fzf_colors = edited
priorities.diagnostics = priorities.user + 5
vim.cmd.colorscheme("default")
assert(priorities.diagnostics == priorities.user + 5)
priorities.diagnostics = original_priority
edited["hl+"] = nil
assert(vim.deep_equal(vim.g.fzf_colors, edited))
assert(not package.loaded["config.theme"])
print("Standalone Iris loading, switching and reload passed")
