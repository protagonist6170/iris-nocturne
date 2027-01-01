local M = {}

-- FzfLua normally assigns the same highlight to hl and hl+. Both it and
-- fzf.vim accept separate defaults via g:fzf_colors, even when loaded later.
local colors = {
  hl = { "fg", "FzfLuaFzfMatch" },
  ["hl+"] = { "fg", "FzfLuaFzfMatchSelected" },
  ["bg+"] = { "bg", "FzfLuaFzfCursorLine" },
}

function M.apply()
  local current = vim.g.fzf_colors
  if current ~= nil and type(current) ~= "table" then
    return
  end
  local added = {}
  for key, spec in pairs(colors) do
    if not current or current[key] == nil then
      added[key] = spec
    end
  end
  if not next(added) then
    return
  end
  vim.g.fzf_colors = vim.tbl_extend("keep", current or {}, added)
  vim.api.nvim_create_autocmd("ColorSchemePre", {
    once = true,
    callback = function()
      local live = vim.g.fzf_colors
      if type(live) ~= "table" then
        return
      end
      for key, spec in pairs(added) do
        if vim.deep_equal(live[key], spec) then
          live[key] = nil
        end
      end
      if not next(live) and current == nil then
        vim.g.fzf_colors = nil
      else
        vim.g.fzf_colors = live
      end
    end,
  })
end

-- Some FzfLua providers request reverse video ahead of g:fzf_colors.
-- Merge these options during plugin setup to cover those providers too.
function M.options()
  -- Keep the rest of the auto-generated colors (border, prompt, etc.).
  local overrides = vim.deepcopy(colors)
  overrides[1] = true
  return {
    defaults = { fzf_colors = overrides },
    winopts = { treesitter = { fzf_colors = false } },
  }
end

-- Use with float_style = "editor" to match the surrounding tool windows.
function M.editor_highlights()
  return {
    normal = "Normal",
    border = "ToolFloatBorder",
    title = "MenuFloatTitle",
    title_flags = "FzfLuaHeaderText",
    help_normal = "Normal",
    help_border = "ToolFloatBorder",
    preview_normal = "Normal",
    preview_border = "ToolFloatBorder",
    preview_title = "MenuFloatTitle",
    fzf = {
      normal = "Normal",
      border = "ToolFloatBorder",
      gutter = "Normal",
      separator = "WinSeparator",
    },
  }
end

return M
