-- Bufferline calls this again on ColorScheme, including file icon highlights.
local M = {}

function M.highlights(defaults)
  if vim.g.colors_name ~= "iris-nocturne" then
    return {}
  end
  local colors = require("iris_nocturne.palette")
  local highlights = {}
  local inactive_background = colors.terminal_inactive
  local foregrounds = {
    buffer_selected = "foreground",
    tab = "comment",
    tab_selected = "member",
    numbers_visible = "muted",
    indicator_visible = "string",
    indicator_selected = "string",
    separator = "border",
    separator_visible = "border",
    separator_selected = "border",
    offset_separator = "border",
    tab_separator = "border",
    tab_separator_selected = "border",
    fill = "subtle",
    background = "comment",
    buffer = "comment",
    buffer_visible = "muted",
    numbers = "comment",
    numbers_selected = "foreground",
    duplicate = "subtle",
    duplicate_visible = "comment",
    duplicate_selected = "muted",
    close_button = "subtle",
    close_button_visible = "comment",
    close_button_selected = "number",
    tab_close = "number",
    modified = "warning",
    modified_visible = "warning",
    modified_selected = "warning",
  }

  for name in pairs(defaults.highlights) do
    local transparent = name:match("_selected$") ~= nil
      or name == "fill"
      or name == "separator"
      or name == "offset_separator"
      or name == "tab_close"
      or name == "trunc_marker"
    highlights[name] = {
      bg = transparent and "NONE" or inactive_background,
      fg = colors[foregrounds[name] or "muted"],
      bold = false,
      italic = false,
    }
  end
  for severity, color in pairs({
    error = colors.error,
    warning = colors.warning,
    info = colors.info,
    hint = colors.hint,
    diagnostic = colors.muted,
  }) do
    for _, suffix in ipairs({ "", "_visible", "_selected" }) do
      local item = highlights[severity .. suffix]
      if item then
        item.fg = color
      end
      local diagnostic = highlights[severity .. "_diagnostic" .. suffix]
      if diagnostic then
        diagnostic.fg = color
      end
    end
  end
  return highlights
end

return M
