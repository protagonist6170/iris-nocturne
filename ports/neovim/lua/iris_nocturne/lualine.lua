-- Components supply their content independently of these palette roles.
local M = {}

local modes = {
  NORMAL = "type",
  INSERT = "added",
  VISUAL = "keyword",
  ["V-LINE"] = "keyword",
  ["V-BLOCK"] = "keyword",
  REPLACE = "error",
  ["V-REPLACE"] = "error",
  COMMAND = "string",
  EX = "string",
  TERMINAL = "preprocessor",
  SHELL = "preprocessor",
}

local roles = {
  readonly = "member",
  modified = "warning",
  branch = "keyword",
  location_icon = "member",
  location = "muted",
  scroll = "member",
  context = "muted",
}

function M.component(name)
  return function()
    if vim.g.colors_name ~= "iris-nocturne" then
      return {}
    end
    local c = require("iris_nocturne.palette")
    if name == "mode" then
      local mode = require("lualine.utils.mode").get_mode()
      return { fg = c[modes[mode] or "foreground"], bg = "NONE", gui = "bold" }
    end
    return { fg = c[roles[name] or name], bg = "NONE" }
  end
end

function M.theme()
  if vim.g.colors_name ~= "iris-nocturne" then
    return "auto"
  end
  local colors = require("iris_nocturne.palette")
  local theme = {}
  -- Keep section colors neutral: lualine also maps a/b/c to z/y/x.
  for _, mode in ipairs({
    "normal",
    "insert",
    "visual",
    "replace",
    "command",
    "terminal",
    "inactive",
  }) do
    theme[mode] = {}
    for _, section in ipairs({ "a", "b", "c" }) do
      theme[mode][section] = {
        fg = mode == "inactive" and colors.subtle or colors.muted,
        bg = "NONE",
        gui = "",
      }
    end
  end
  return theme
end

return M
