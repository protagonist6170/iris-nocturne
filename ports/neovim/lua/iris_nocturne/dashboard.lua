-- Each logo height has its own gradient, even across dashboard resizes.
local M = {}

function M.group(height, row)
  if vim.g.colors_name ~= "iris-nocturne" then
    return "SnacksDashboardHeader"
  end
  return ("SnacksDashboardLogo%d_%d"):format(height, row)
end

function M.register(height, blend)
  local function paint()
    local c = require("iris_nocturne.palette")
    for row = 1, height do
      local progress = (row - 1) / math.max(1, height - 1)
      vim.api.nvim_set_hl(0, M.group(height, row), {
        fg = blend(c.type, c.accent, progress),
        bg = "NONE",
        bold = false,
        italic = false,
      })
    end
  end
  local name = "IrisNocturneLogo" .. height
  vim.api.nvim_create_autocmd("ColorScheme", {
    group = vim.api.nvim_create_augroup(name, { clear = true }),
    pattern = "iris-nocturne",
    callback = paint,
  })
  if vim.g.colors_name == "iris-nocturne" then
    paint()
  end
end

return M
