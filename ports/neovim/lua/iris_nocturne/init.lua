local M = {}

local defaults = { transparent = false, italic_comments = true }
local settings = defaults
local previous_ansi

local function set_terminal_colors(ansi)
  if not previous_ansi then
    previous_ansi = {}
    for index = 0, 15 do
      previous_ansi[index] = vim.g["terminal_color_" .. index]
    end
    vim.api.nvim_create_autocmd("ColorSchemePre", {
      once = true,
      callback = function()
        for index = 0, 15 do
          local key = "terminal_color_" .. index
          if vim.g[key] == ansi[index + 1] then
            vim.g[key] = previous_ansi[index]
          end
        end
        previous_ansi = nil
      end,
    })
  end
  for index, color in ipairs(ansi) do
    vim.g["terminal_color_" .. (index - 1)] = color
  end
end

-- Neovim draws document references at user priority. A higher diagnostic
-- underline keeps its curl and severity color over the reference background.
local function prioritize_diagnostics()
  local priorities = (vim.hl or vim.highlight).priorities
  local previous = priorities.diagnostics
  local priority = priorities.user + 1
  if previous >= priority then
    return
  end
  priorities.diagnostics = priority
  vim.api.nvim_create_autocmd("ColorSchemePre", {
    once = true,
    callback = function()
      if priorities.diagnostics == priority then
        priorities.diagnostics = previous
      end
    end,
  })
end

function M.setup(options)
  settings = vim.tbl_extend("force", defaults, options or {})
  require("iris_nocturne.semantic").setup()
end

-- Opt-in plugin adapters. No plugin is loaded to construct this table.
function M.ui()
  -- Fail during setup if an incomplete installation lacks core modules.
  require("iris_nocturne.palette")
  require("iris_nocturne.integrations")
  local fzf = require("iris_nocturne.fzf")
  return {
    windows = require("iris_nocturne.windows").get(settings),
    bufferline = require("iris_nocturne.bufferline").highlights,
    lualine = require("iris_nocturne.lualine"),
    dashboard = require("iris_nocturne.dashboard"),
    picker = fzf.options(),
    picker_hls = settings.float_style == "editor" and fzf.editor_highlights() or {},
    yank = "IrisNocturneYank",
    ruler = "VirtColumnCursorLine",
  }
end

function M.load(options)
  require("iris_nocturne.semantic").setup()
  options = vim.tbl_extend("force", settings, options or {})
  local c = require("iris_nocturne.palette")
  vim.cmd("highlight clear")
  vim.o.background = "dark"
  vim.g.colors_name = "iris-nocturne"
  local bg = options.transparent and "NONE" or c.background
  local surface = options.transparent and "NONE" or c.surface

  local groups = {
    Normal = { fg = c.foreground, bg = bg },
    NormalNC = { fg = c.foreground, bg = bg },
    NormalFloat = { fg = c.foreground, bg = c.terminal_float },
    FloatBorder = { fg = c.terminal_float_border, bg = c.terminal_float },
    FloatTitle = { fg = c.accent, bg = c.terminal_float, bold = true },
    ColorColumn = { bg = c.terminal_surface },
    Cursor = { fg = c.background, bg = c.accent },
    CursorLine = {
      bg = options.cursorline == "raised" and c.terminal_raised
        or c.terminal_current_line,
    },
    CursorColumn = { bg = c.terminal_surface },
    CursorLineNr = { fg = c.accent, bold = true },
    LineNr = { fg = c.subtle },
    SignColumn = { bg = bg },
    FoldColumn = { fg = c.subtle, bg = bg },
    Folded = {
      fg = c.comment,
      bg = options.transparent and "NONE" or c.line,
    },
    WinSeparator = { fg = c.terminal_border },
    EndOfBuffer = { fg = c.border },
    NonText = { fg = c.subtle },
    Whitespace = { fg = c.border },
    SpecialKey = { fg = c.subtle },
    Conceal = { fg = c.comment },
    Visual = { bg = c.editor_selection },
    VisualNOS = { bg = c.terminal_inactive },
    QuickFixLine = { bg = c.terminal_raised },
    Search = { fg = c.editor_emphasis_text, bg = c.editor_find_match },
    IrisNocturneYank = { link = "Search" },
    CurSearch = { fg = c.background, bg = c.editor_find_current },
    MatchParen = {
      fg = c.editor_emphasis_text,
      bg = c.editor_bracket_match,
      bold = true,
    },
    PmenuSel = { fg = c.foreground, bg = c.editor_completion_selection },
    PmenuSbar = { bg = c.terminal_surface },
    PmenuThumb = { bg = c.subtle },
    PmenuMatch = { fg = c.constant, bold = true },
    PmenuMatchSel = {
      fg = c.terminal_match_text,
      bg = c.editor_completion_selection,
      bold = true,
    },
    StatusLine = {
      fg = c.foreground,
      bg = options.transparent and "NONE" or c.raised,
    },
    StatusLineNC = { fg = c.muted, bg = surface },
    TabLine = { fg = c.muted, bg = surface },
    TabLineFill = { bg = surface },
    TabLineSel = { fg = c.foreground, bg = c.terminal_raised, bold = true },
    Directory = { fg = c.type },
    Title = { fg = c.type, bold = true },
    Question = { fg = c.hint },
    MoreMsg = { fg = c.added },
    ModeMsg = { fg = c.accent, bold = true },
    WarningMsg = { fg = c.warning },
    ErrorMsg = { fg = c.error },
    Error = { fg = c.error, underline = true },
    Todo = { fg = c.warning, bold = true },
    Comment = { fg = c.comment, italic = options.italic_comments },
    Constant = { fg = c.member_reference },
    String = { fg = c.string },
    Character = { fg = c.string },
    Number = { fg = c.number },
    Boolean = { fg = c.constant },
    Float = { fg = c.number },
    Identifier = { fg = c.foreground },
    Function = { fg = c.function_reference },
    Statement = { fg = c.keyword },
    Conditional = { fg = c.keyword, italic = true },
    Operator = { fg = c.operator },
    Keyword = { fg = c.keyword },
    PreProc = { fg = c.preprocessor },
    Type = { fg = c.type_reference },
    StorageClass = { fg = c.keyword },
    Structure = { fg = c.keyword },
    Typedef = { fg = c.type_reference },
    Special = { fg = c.constant },
    SpecialChar = { fg = c.preprocessor },
    Delimiter = { fg = c.punctuation },
    Underlined = { fg = c.member, underline = true },
    Ignore = { fg = c.subtle },
    DiffAdd = { bg = c.terminal_diff_add },
    DiffChange = { bg = c.diff_change },
    DiffDelete = { fg = c.deleted, bg = c.terminal_diff_delete },
    DiffText = { bg = c.editor_diff_change_emphasis, bold = true },
    DiffTextAdd = { bg = c.editor_diff_add_emphasis, bold = true },
    Added = { fg = c.added },
    Changed = { fg = c.changed },
    Removed = { fg = c.deleted },
    LspReferenceText = { bg = c.editor_reference_text },
    LspReferenceRead = {
      bg = c.terminal_reference,
      sp = c.terminal_reference_underline,
      underline = true,
    },
    LspReferenceWrite = {
      bg = c.terminal_reference_write,
      sp = c.terminal_reference_write_underline,
      underline = true,
    },
    LspSignatureActiveParameter = { fg = c.member, bold = true },
    LspInlayHint = {
      fg = c.terminal_inlay,
      bg = options.transparent and "NONE" or c.line,
    },
    SnippetTabstop = { bg = c.terminal_raised },
    ["@variable"] = { fg = c.variable_reference },
    ["@variable.builtin"] = { fg = c.builtin_variable },
    ["@attribute.builtin"] = { fg = c.decorator },
    ["@variable.parameter.builtin"] = { fg = c.builtin_variable },
    ["@variable.parameter"] = { fg = c.parameter_reference },
    ["@variable.member"] = { fg = c.field_reference },
    ["@property"] = { fg = c.field_reference },
    ["@function.builtin"] = { fg = c.function_reference },
    ["@constructor"] = { fg = c.type_reference },
    ["@attribute"] = { fg = c.decorator },
    ["@type.builtin"] = { fg = c.builtin_type },
    ["@module"] = { fg = c.namespace_reference },
    ["@label"] = { fg = c.keyword },
    ["@tag"] = { fg = c.type_reference },
    ["@tag.attribute"] = { fg = c.namespace_reference },
    ["@markup.heading"] = { fg = c.type, bold = true },
    ["@markup.strong"] = { bold = true },
    ["@markup.italic"] = { italic = true },
    ["@markup.strikethrough"] = { strikethrough = true },
    ["@markup.raw"] = { fg = c.string },
    ["@markup.link.label"] = { fg = c.member },
    ["@markup.link.url"] = { fg = c.member, underline = true },
    ["@markup.list"] = { fg = c.operator },
    ["@diff.plus"] = { fg = c.added },
    ["@diff.minus"] = { fg = c.deleted },
    ["@diff.delta"] = { fg = c.changed },
    ["@lsp.mod.deprecated"] = { strikethrough = true },
    -- Unclassified semantic ranges must not erase more specific syntax colors.
    ["@lsp.type.operator"] = {},
    ["@lsp.type.string"] = {},
    ["@lsp.type.regexp"] = {},
    ["@lsp.type.comment"] = {},
    ["@string.documentation"] = { fg = c.documentation },
    IrisNocturneRegexp = { fg = c.regexp },
    ["@string.special.url"] = { fg = c.field_reference, underline = true },
    ["@string.special.symbol"] = { fg = c.parameter_reference },
    ["@markup"] = { fg = c.foreground },
    ["@markup.underline"] = { underline = true },
    ["@markup.math"] = { fg = c.type_reference },
    ["@markup.quote"] = { fg = c.parameter_reference },
    ["@markup.environment"] = { fg = c.parameter_reference },
    ["@markup.environment.name"] = { fg = c.type_reference },
    ["@markup.link"] = { fg = c.field_reference },
    ["@markup.list.checked"] = { fg = c.added },
    ["@markup.list.unchecked"] = { fg = c.punctuation },
    ["@comment.warning"] = { fg = c.warning, bold = true },
    ["@comment.hint"] = { fg = c.hint },
    ["@comment.note"] = { fg = c.info },
    ["@property.json"] = { fg = c.field_reference },
    ["@property.yaml"] = { fg = c.field_reference },
    ["@property.toml"] = { fg = c.field_reference },
    ["@type.toml"] = { fg = c.namespace_reference },
    ["@type.yaml"] = { fg = c.namespace_reference },
    ["@label.yaml"] = { fg = c.namespace_reference },
    ["@string.special.yaml"] = { fg = c.namespace_reference },
    ["@string.special.toml"] = { fg = c.number },
    ["@keyword.import.c"] = { fg = c.preprocessor },
    ["@keyword.import.cpp"] = { fg = c.preprocessor },
    ["@constant.regex"] = { fg = c.type_reference },
    ["@variable.builtin.regex"] = { fg = c.regexp },
    ["@operator.regex"] = { fg = c.operator },
    ["@number.regex"] = { fg = c.number },
    ["@punctuation.bracket.regex"] = { fg = c.type_reference },
    ["@punctuation.delimiter.regex"] = { fg = c.punctuation },
    ["@string.escape.regex"] = { fg = c.preprocessor },
    ["@string.special.regex"] = { fg = c.keyword },
  }

  local links = {
    Repeat = "Statement",
    Label = "Statement",
    Exception = "Statement",
    Include = "PreProc",
    Define = "PreProc",
    Macro = "PreProc",
    PreCondit = "PreProc",
    Debug = "Special",
    SpecialComment = "Comment",
    Pmenu = "NormalFloat",
    IncSearch = "CurSearch",
    Substitute = "Search",
    ["@comment"] = "Comment",
    ["@comment.documentation"] = "Comment",
    ["@comment.todo"] = "Todo",
    ["@comment.error"] = "Error",
    ["@constant"] = "Constant",
    ["@constant.builtin"] = "Constant",
    ["@constant.macro"] = "PreProc",
    ["@string"] = "String",
    ["@string.escape"] = "SpecialChar",
    ["@string.regexp"] = "IrisNocturneRegexp",
    ["@string.special"] = "SpecialChar",
    ["@character"] = "Character",
    ["@number"] = "Number",
    ["@number.float"] = "Float",
    ["@boolean"] = "Boolean",
    ["@function"] = "Function",
    ["@function.call"] = "Function",
    ["@function.method"] = "Function",
    ["@function.method.call"] = "Function",
    ["@function.macro"] = "PreProc",
    ["@type"] = "Type",
    ["@type.definition"] = "Type",
    ["@keyword"] = "Keyword",
    ["@keyword.conditional"] = "Conditional",
    ["@keyword.conditional.ternary"] = "Operator",
    ["@keyword.repeat"] = "Repeat",
    ["@keyword.exception"] = "Exception",
    ["@keyword.function"] = "Keyword",
    ["@keyword.return"] = "Keyword",
    ["@keyword.coroutine"] = "Keyword",
    ["@keyword.operator"] = "Keyword",
    ["@keyword.type"] = "Keyword",
    ["@keyword.modifier"] = "Keyword",
    ["@keyword.directive.define"] = "Define",
    ["@module.builtin"] = "@module",
    ["@punctuation.delimiter"] = "Delimiter",
    ["@punctuation.bracket"] = "Delimiter",
    ["@punctuation.special"] = "SpecialChar",

    ["@keyword.directive"] = "PreProc",
    ["@keyword.import"] = "Keyword",
    ["@operator"] = "Operator",
    ["@punctuation"] = "Delimiter",
    ["@tag.delimiter"] = "Operator",
    ["@lsp.type.namespace"] = "@module",
    ["@lsp.type.type"] = "Type",
    ["@lsp.type.class"] = "Type",
    ["@lsp.type.enum"] = "Type",
    ["@lsp.type.interface"] = "Type",
    ["@lsp.type.struct"] = "Type",
    ["@lsp.type.typeParameter"] = "Type",
    ["@lsp.type.parameter"] = "@variable.parameter",
    ["@lsp.type.variable"] = "@variable",
    ["@lsp.type.property"] = "@property",
    ["@lsp.type.enumMember"] = "Constant",
    ["@lsp.type.function"] = "Function",
    ["@lsp.type.method"] = "Function",
    ["@lsp.type.macro"] = "PreProc",
    ["@lsp.type.keyword"] = "Keyword",
    ["@lsp.type.modifier"] = "Keyword",
    ["@lsp.type.number"] = "Number",
    ["@lsp.type.decorator"] = "@attribute",
  }
  for name, target in pairs(links) do
    groups[name] = { link = target }
  end
  for _, severity in ipairs({ "Error", "Warn", "Info", "Hint", "Ok" }) do
    local color = ({
      Error = c.error,
      Warn = c.warning,
      Info = c.info,
      Hint = c.hint,
      Ok = c.added,
    })[severity]
    groups["Diagnostic" .. severity] = { fg = color }
    groups["DiagnosticSign" .. severity] = { fg = color, bg = bg }
    groups["DiagnosticFloating" .. severity] =
      { fg = color, bg = c.terminal_float }
    groups["DiagnosticVirtualText" .. severity] =
      { fg = color, bg = c.terminal_surface }
    groups["DiagnosticUnderline" .. severity] = { sp = color, undercurl = true }
  end
  for name, color in pairs({
    Bad = c.error,
    Cap = c.warning,
    Local = c.info,
    Rare = c.hint,
  }) do
    groups["Spell" .. name] = { sp = color, undercurl = true }
  end
  groups = vim.tbl_extend(
    "force",
    groups,
    require("iris_nocturne.integrations").get(c, options)
  )
  for name, attributes in pairs(groups) do
    vim.api.nvim_set_hl(0, name, attributes)
  end
  require("iris_nocturne.semantic").highlights(c)
  prioritize_diagnostics()
  set_terminal_colors(c.ansi)
  require("iris_nocturne.fzf").apply()
end

return M
