-- Native window options are often cached by plugins before ColorScheme runs.
-- Only supply fallback links for slots that the new scheme left undefined.
local M = {}

local floats = {
  border = "ToolFloatBorder",
  title = "MenuFloatTitle",
  thumb = "DocScrollThumb",
  preview = "Normal:Normal,NormalFloat:Normal",
  diagnostic = table.concat({
    "DiagnosticFloatingError:DiagnosticError",
    "DiagnosticFloatingWarn:DiagnosticWarn",
    "DiagnosticFloatingInfo:DiagnosticInfo",
    "DiagnosticFloatingHint:DiagnosticHint",
  }, ","),
  blink = "Normal:Normal,FloatBorder:ToolFloatBorder,"
    .. "CursorLine:BlinkCmpMenuSelection,Search:None",
  documentation = "Normal:Normal,FloatBorder:ToolFloatBorder,"
    .. "EndOfBuffer:Normal,BlinkCmpDocSeparator:WinSeparator",
  scratch = "NormalFloat:Normal,FloatBorder:ToolFloatBorder,"
    .. "SnacksScratchTitle:MenuFloatTitle,SnacksFooterKey:MenuFloatTitle,"
    .. "SnacksFooter:Normal",
  history = "Normal:Normal,FloatBorder:ToolFloatBorder,FloatTitle:MenuFloatTitle",
  hover = { Normal = "Normal", FloatBorder = "NoiceDocBorder" },
  confirm = { FloatTitle = "NoiceConfirmTitle" },
}

local split = {
  mark = "SplitMark",
  file = "SplitFile",
  quiet = "SplitQuiet",
  edit = "SplitEdit",
  line = "SplitInactiveLine",
  number = "SplitInactiveNumber",
}

local function fallback()
  local links = {
    ToolFloatBorder = "FloatBorder",
    MenuFloatTitle = "FloatTitle",
    NoiceConfirmTitle = "FloatTitle",
    NoiceDocBorder = "FloatBorder",
    GitSignsPreviewBorder = "FloatBorder",
    DiagnosticFloatBorder = "FloatBorder",
    DocScrollThumb = "PmenuThumb",
    SplitFile = "WinBar",
    SplitQuiet = "WinBarNC",
    SplitMark = "Title",
    SplitEdit = "WarningMsg",
    SplitInactiveNumber = "LineNr",
    FzfLuaFzfMatchSelected = "Search",
    FzfLuaFzfMatch = "Search",
    FzfLuaFzfCursorLine = "CursorLine",
  }
  if vim.g.colors_name ~= "iris-nocturne" then
    links.SplitInactiveLine = "Normal"
  end
  for group, link in pairs(links) do
    vim.api.nvim_set_hl(0, group, { link = link, default = true })
  end
end

function M.get(options)
  local windows = {}
  if options.float_style == "editor" then
    windows = vim.deepcopy(floats)
  end
  if options.winbar then
    windows.split = vim.deepcopy(split)
  end
  -- Keep links alive for already configured plugins across theme switches.
  vim.api.nvim_create_autocmd("ColorScheme", {
    group = vim.api.nvim_create_augroup("IrisWindowLinks", { clear = true }),
    callback = fallback,
  })
  fallback()
  return windows
end

return M
