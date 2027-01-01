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

-- Plugins can cache these names. Keep only groups that a caller has
-- actually requested, including when a later setup resets the options.
local links = {}
local listening = false

local function fallback()
  for group, link in pairs(links) do
    if group ~= split.line or vim.g.colors_name ~= "iris-nocturne" then
      vim.api.nvim_set_hl(0, group, { link = link, default = true })
    end
  end
end

function M.get(options)
  local windows = {}
  if options.float_style == "editor" then
    windows = vim.deepcopy(floats)
    links[windows.border] = "FloatBorder"
    links[windows.title] = "FloatTitle"
    links[windows.thumb] = "PmenuThumb"
    links.NoiceConfirmTitle = "FloatTitle"
    links.NoiceDocBorder = "FloatBorder"
    links.GitSignsPreviewBorder = "FloatBorder"
    links.DiagnosticFloatBorder = "FloatBorder"
    links.FzfLuaFzfMatchSelected = "Search"
    links.FzfLuaFzfMatch = "Search"
    links.FzfLuaFzfCursorLine = "CursorLine"
  end
  if options.winbar then
    windows.split = vim.deepcopy(split)
    links[split.file] = "WinBar"
    links[split.quiet] = "WinBarNC"
    links[split.mark] = "Title"
    links[split.edit] = "WarningMsg"
    links[split.number] = "LineNr"
    links[split.line] = "Normal"
  end
  if next(windows) then
    if not listening then
      vim.api.nvim_create_autocmd("ColorScheme", {
        group = vim.api.nvim_create_augroup("IrisWindowLinks", { clear = true }),
        callback = fallback,
      })
      listening = true
    end
    fallback()
  end
  return windows
end

return M
