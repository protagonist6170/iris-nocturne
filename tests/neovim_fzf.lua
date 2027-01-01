-- Inspect the actual FzfLua color arguments without opening a picker.
local plugin = assert(arg[1], "expected the fzf-lua runtime directory")
vim.opt.runtimepath = { vim.fn.getcwd() .. "/ports/neovim", plugin, vim.env.VIMRUNTIME }
vim.opt.termguicolors = true
vim.cmd.colorscheme("iris-nocturne")
local fzf = require("fzf-lua")
local function check(provider)
  local opts = assert(fzf.config.normalize_opts({}, provider))
  local colors = {}
  for key, value in fzf.core.create_fzf_colors(opts):gmatch("([^,:]+):([^,]+)") do
    colors[key] = value:upper()
  end
  for key, expected in pairs({
    hl = "#9DA9FF",
    ["hl+"] = "#D2B5FF",
    ["bg+"] = "#413E7A",
    border = "#5D6D9A",
    separator = "#6E6A92",
    prompt = "#9DA9FF",
  }) do
    assert(colors[key] == expected, provider .. " " .. key .. ": " .. tostring(colors[key]))
  end
  if provider == "blines" then
    assert(opts.winopts.treesitter.enabled, "lost Tree-sitter highlighting")
  end
end

fzf.setup({ fzf_colors = true })
check("files")
fzf.setup(require("iris_nocturne.fzf").options())
for _, provider in ipairs({
  "files", "git.files", "buffers", "lines", "blines", "grep",
  "highlights", "command_history", "search_history",
}) do
  check(provider)
end
print("FzfLua match, current row, border and separator colors passed")
