-- Run without a user configuration, plugins, or installed parsers.
local root = vim.fn.getcwd() .. "/ports/neovim"
vim.opt.runtimepath = { root, vim.env.VIMRUNTIME }
local name = "iris-nocturne"
local priorities = vim.hl.priorities
local original_priority = priorities.diagnostics
assert(vim.tbl_contains(vim.fn.getcompletion(name, "color"), name))
local iris = require("iris_nocturne")
iris.setup()
assert(vim.tbl_isempty(iris.ui().windows))
assert(vim.fn.exists("#IrisWindowLinks") == 0)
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

-- Optional adapters are usable without installing the UI plugins.
iris.setup({ transparent = true, float_style = "editor", cursorline = "raised", winbar = true })
vim.cmd.colorscheme(name)
local palette = require("iris_nocturne.palette")
local function style(group)
  return vim.api.nvim_get_hl(0, { name = group, link = false })
end
local function rgb(value)
  return tonumber(value:sub(2), 16)
end
assert(style("CursorLine").bg == rgb(palette.terminal_raised))
assert(vim.deep_equal(style("IrisNocturneYank"), style("Search")))
assert(style("SplitFile").bg == style("CursorLine").bg)
assert(style("SplitEdit").fg == rgb(palette.warning))
assert(style("DropBarMenuHoverEntry").bg == rgb(palette.terminal_float_selection))
assert(style("NoiceCmdlinePopup").bg == nil)
assert(style("NoiceCmdlinePopupBorder").fg == rgb(palette.terminal_float_border))
assert(style("WhichKey").bg == nil and style("NormalFloat").bg ~= nil)
local fzf_style = require("iris_nocturne.fzf").editor_highlights()
assert(style(fzf_style.border).fg == style("ToolFloatBorder").fg)
local line = require("iris_nocturne.lualine")
assert(line.theme().inactive.c.fg == palette.subtle)
assert(line.component("branch")().fg == palette.keyword)
assert(line.component("modified")().fg == palette.warning)
local bufferline = require("iris_nocturne.bufferline")
local defaults = { highlights = {
  modified = {}, buffer_selected = {}, warning_visible = {}, error_diagnostic = {},
} }
local tabs = bufferline.highlights(defaults)
assert(tabs.modified.fg == palette.warning and tabs.modified.bg == palette.terminal_inactive)
assert(tabs.buffer_selected.bg == "NONE")
assert(tabs.warning_visible.fg == palette.warning and tabs.error_diagnostic.fg == palette.error)
local logo = require("iris_nocturne.dashboard")
logo.register(2, function(first, last, alpha)
  return alpha == 0 and last or first
end)
assert(style(logo.group(2, 1)).fg == rgb(palette.accent))
assert(style(logo.group(2, 2)).fg == rgb(palette.type))
vim.cmd.colorscheme("default")
assert(logo.group(2, 1) == "SnacksDashboardHeader")
assert(line.theme() == "auto" and vim.tbl_isempty(line.component("branch")()))
assert(vim.tbl_isempty(bufferline.highlights(defaults)))
iris.setup()
vim.cmd.colorscheme(name)
assert(style("CursorLine").bg == rgb(palette.terminal_current_line))
assert(style("WhichKey").bg == rgb(palette.terminal_float))
assert(style(logo.group(2, 1)).fg == rgb(palette.accent))
print("Optional Iris integrations and defaults passed")

local function check_appearance(transparent, italic)
  local normal = style("Normal")
  local comment = style("Comment")
  assert((normal.bg == nil) == transparent, "unexpected Normal background")
  assert((comment.italic == true) == italic, "unexpected Comment style")
  for _, group in ipairs({
    "DropBarMenuNormalFloat",
    "WhichKeyNormal",
    "NoiceCmdlinePopup",
    "NoiceConfirm",
    "NeoTreeFloatNormal",
    "LazyNormal",
    "MasonNormal",
    "NoicePopup",
    "DapUIFloatNormal",
    "FlashPrompt",
  }) do
    local hl = style(group)
    assert(hl.fg == normal.fg and hl.bg == normal.bg, group .. " background")
  end
  local separator = style("WinSeparator")
  assert(separator.fg == rgb(palette.terminal_border))
  for _, group in ipairs({
    "TreesitterContextBottom",
    "TreesitterContextLineNumberBottom",
  }) do
    local hl = style(group)
    assert(hl.underline and hl.sp == separator.fg, group .. " divider")
    assert(not hl.fg and not hl.bg, group .. " syntax and background")
  end
  assert(style("CursorLine").bg == rgb(palette.terminal_raised))
  assert(style("SplitFile").bg == style("CursorLine").bg)
  assert(style("SplitInactiveNumber").fg == style("LineNr").fg)
  local edge = palette.terminal_float_border
  for _, group in ipairs({
    "ToolFloatBorder",
    "NoicePopupBorder",
    "NoiceDocBorder",
    "SnacksInputBorder",
    "WhichKeyBorder",
    "NeoTreeFloatBorder",
    "DiagnosticFloatBorder",
    "GitSignsPreviewBorder",
    "DropBarMenuFloatBorder",
  }) do
    local hl = style(group)
    assert(hl.fg == rgb(edge) and not hl.bg, group .. " edge")
  end
  local selection = style("DropBarMenuHoverEntry")
  assert(selection.bg and selection.bg ~= normal.bg, "invisible menu selection")
end

for _, flags in ipairs({ { true, true }, { false, true }, { true, false } }) do
  iris.setup({
    float_style = "editor",
    cursorline = "raised",
    winbar = true,
    transparent = flags[1],
    italic_comments = flags[2],
  })
  vim.cmd.colorscheme(name)
  check_appearance(flags[1], flags[2])
end
vim.cmd.colorscheme("default")
iris.setup({ winbar = true })
assert(iris.ui().windows.split)
assert(vim.fn.hlexists("ToolFloatBorder") == 0 or
  vim.api.nvim_get_hl(0, { name = "ToolFloatBorder" }).link ~= "FloatBorder")
assert(vim.api.nvim_get_hl(0, { name = "SplitInactiveLine" }).link == "Normal")

-- Opting into UI adapters does not require any installed plugins.
iris.setup({ float_style = "editor", winbar = true })
local ui = iris.ui()
vim.cmd.colorscheme(name)
assert(style(ui.windows.border).fg == rgb(palette.terminal_float_border))
assert(ui.windows.split.file == "SplitFile")
assert(ui.windows.blink:find("FloatBorder:ToolFloatBorder", 1, true))
assert(ui.picker_hls.title == ui.windows.title)
vim.cmd.colorscheme("default")
for group, target in pairs({
  ToolFloatBorder = "FloatBorder",
  MenuFloatTitle = "FloatTitle",
  SplitFile = "WinBar",
  DocScrollThumb = "PmenuThumb",
}) do
  assert(vim.api.nvim_get_hl(0, { name = group }).link == target, group)
end
iris.setup()
vim.cmd.colorscheme(name)
assert(not iris.ui().windows.blink)
assert(vim.api.nvim_get_hl(0, { name = ui.windows.border }).link == "FloatBorder")
print("Window adapter defaults and switch fallback passed")
