-- Plugin highlight mappings adapted from Catppuccin (licenses/catppuccin-LICENSE).
local M = {}

function M.get(c, options)
  local groups = {}
  local background = options.transparent and "NONE" or c.background
  local surface = options.transparent and "NONE" or c.surface
  local function paint(role, names, attributes)
    for name in names:gmatch("%S+") do
      groups[name] = vim.tbl_extend("force", { fg = c[role] }, attributes or {})
    end
  end
  local function link(target, names)
    for name in names:gmatch("%S+") do
      groups[name] = { link = target }
    end
  end

  -- Completion keeps syntax categories distinct, including delayed initialization.
  link("Pmenu", "BlinkCmpMenu")
  link(
    "FloatBorder",
    "BlinkCmpMenuBorder BlinkCmpDocBorder BlinkCmpSignatureHelpBorder"
  )
  groups.BlinkCmpMenuSelection =
    { fg = c.foreground, bg = c.editor_completion_selection, bold = true }
  link("PmenuThumb", "BlinkCmpScrollBarThumb")
  link("PmenuSbar", "BlinkCmpScrollBarGutter")
  link("Normal", "BlinkCmpLabel")
  paint("terminal_match_text", "BlinkCmpLabelMatch", { bold = true })
  paint("subtle", "BlinkCmpLabelDeprecated", { strikethrough = true })
  link("Comment", "BlinkCmpLabelDetail BlinkCmpLabelDescription BlinkCmpSource")
  link("NonText", "BlinkCmpGhostText")
  link("NormalFloat", "BlinkCmpDoc BlinkCmpSignatureHelp BlinkCmpDocSeparator")
  groups.BlinkCmpDocCursorLine = { bg = c.terminal_float_selection }
  link("LspSignatureActiveParameter", "BlinkCmpSignatureHelpActiveParameter")
  local kinds = {
    foreground = "Text Variable Operator",
    function_reference = "Method Function",
    ["function"] = "Event",
    type = "Constructor Class Interface Module File Folder Struct TypeParameter",
    member = "Field Property Reference",
    constant = "Unit Value Enum EnumMember Constant",
    keyword = "Keyword",
    accent = "Snippet",
    number = "Color",
  }
  paint("type", "BlinkCmpKind")
  for role, names in pairs(kinds) do
    for name in names:gmatch("%S+") do
      paint(role, "BlinkCmpKind" .. name)
    end
  end

  -- Mini's icon provider is also used by file lists and the path bar.
  for name, role in pairs({
    Azure = "info",
    Blue = "type",
    Cyan = "preprocessor",
    Green = "added",
    Grey = "foreground",
    Orange = "string",
    Purple = "keyword",
    Red = "error",
    Yellow = "warning",
  }) do
    paint(role, "MiniIcons" .. name)
  end
  for name, role in pairs({
    Fixme = "error",
    Hack = "warning",
    Note = "member",
    Todo = "hint",
  }) do
    groups["MiniHipatterns" .. name] =
      { fg = c.background, bg = c[role], bold = true }
  end

  -- Fzf's terminal colors must not fall back to named X11 colors.
  link("NormalFloat", "FzfLuaNormal FzfLuaHelpNormal FzfLuaPreviewNormal")
  link("FloatBorder", "FzfLuaBorder FzfLuaHelpBorder FzfLuaPreviewBorder")
  link("FloatTitle", "FzfLuaTitle FzfLuaPreviewTitle")
  link("NonText", "FzfLuaDirPart")
  paint(
    "keyword",
    "FzfLuaHeaderBind FzfLuaTabMarker FzfLuaLivePrompt FzfLuaFzfMarker"
  )
  paint("subtle", "FzfLuaBufNr")
  paint("member", "FzfLuaHeaderText")
  paint("constant", "FzfLuaBufFlagCur FzfLuaLiveSym FzfLuaFzfMatchSelected")
  paint("accent", "FzfLuaFzfMatch FzfLuaFzfPrompt FzfLuaFzfPointer")
  paint("type", "FzfLuaPathColNr FzfLuaBufFlagAlt")
  paint("added", "FzfLuaPathLineNr")
  paint("keyword", "FzfLuaBufName")
  paint("member", "FzfLuaTabTitle")
  link("NormalFloat", "FzfLuaFzfNormal")
  groups.FzfLuaFzfCursorLine = { bg = c.terminal_raised }
  link("FloatBorder", "FzfLuaFzfBorder")
  link("WinSeparator", "FzfLuaFzfSeparator")
  link("NonText", "FzfLuaFzfInfo")

  -- Test summaries and search results retain status and match semantics.
  paint("added", "NeotestPassed")
  paint("error", "NeotestFailed NeotestTarget")
  paint("warning", "NeotestRunning NeotestWatching")
  paint("type", "NeotestSkipped NeotestFile NeotestDir")
  paint("foreground", "NeotestTest NeotestUnknown")
  paint("keyword", "NeotestNamespace")
  paint("comment", "NeotestIndent NeotestExpandMarker")
  paint("number", "NeotestAdapterName")
  paint("type", "NeotestWinSelect", { bold = true })
  paint("string", "NeotestMarked", { bold = true })
  groups.NeotestFocused = { bold = true, underline = true }
  link("Search", "GrugFarResultsMatch")
  paint("changed", "GrugFarResultsChangeIndicator", { bg = "NONE" })
  paint("deleted", "GrugFarResultsRemoveIndicator", { bg = "NONE" })
  paint("added", "GrugFarResultsAddIndicator", { bg = "NONE" })

  -- Debugger controls and variables use the same roles as source code.
  paint("error", "DapBreakpoint DapUIStop DapUIWatchesError")
  paint("warning", "DapBreakpointCondition")
  paint("keyword", "DapBreakpointRejected DapUIType")
  paint(
    "member",
    "DapLogPoint DapUIScope DapUIValue DapUIDecoration DapUIStoppedThread DapUILineNumber DapUIBreakpointsPath"
  )
  paint("hint", "DapStopped")
  paint("number", "DapUIWatchesEmpty")
  paint("foreground", "DapUIVariable")
  paint("changed", "DapUIModifiedValue")
  paint("string", "DapUIWinSelect")
  paint(
    "added",
    "DapUIThread DapUIWatchesValue DapUIBreakpointsInfo DapUIPlayPause DapUIRestart"
  )
  paint("added", "DapUIBreakpointsCurrentLine", { bold = true })
  paint("accent", "DapUISource")
  paint("subtle", "DapUIBreakpointsDisabledLine DapUIUnavailable")
  link("FloatBorder", "DapUIFloatBorder")
  paint("type", "DapUIStepOver DapUIStepInto DapUIStepBack DapUIStepOut")
  for _, name in ipairs({
    "StepOver",
    "StepInto",
    "StepBack",
    "StepOut",
    "Stop",
    "PlayPause",
    "Restart",
    "Unavailable",
  }) do
    link("DapUI" .. name, "DapUI" .. name .. "NC")
  end

  -- File tree and Git state preserve their independent colors.
  paint("foreground", "NeoTreeNormal NeoTreeNormalNC", { bg = surface })
  paint("type", "NeoTreeDirectoryName NeoTreeDirectoryIcon")
  paint("type", "NeoTreeRootName", { bold = true })
  paint(
    "subtle",
    "NeoTreeExpander NeoTreeGitIgnored NeoTreeTabInactive",
    { bg = surface }
  )
  paint("comment", "NeoTreeSymbolicLinkTarget")
  paint("keyword", "NeoTreeFileNameOpened")
  paint("warning", "NeoTreeGitUntracked")
  paint("string", "NeoTreeModified")
  paint("added", "NeoTreeGitAdded NeoTreeGitStaged")
  paint("error", "NeoTreeGitConflict NeoTreeGitDeleted")
  paint("changed", "NeoTreeGitModified NeoTreeGitUnstaged")
  link("FloatBorder", "NeoTreeFloatBorder")
  link("FloatTitle", "NeoTreeFloatTitle")
  groups.NeoTreeTitleBar = { fg = c.foreground, bg = c.terminal_raised }
  paint("comment", "NeoTreeDimText")
  paint("keyword", "NeoTreeFilterTerm", { bold = true })
  paint("accent", "NeoTreeTabActive", { bg = surface, bold = true })
  groups.NeoTreeTabSeparatorActive = { fg = surface, bg = surface }
  groups.NeoTreeTabSeparatorInactive = { fg = surface, bg = surface }
  paint(
    "terminal_border",
    "NeoTreeIndentMarker NeoTreeVertSplit NeoTreeWinSeparator",
    { bg = surface }
  )
  for kind, role in pairs({
    Add = "added",
    Change = "changed",
    Delete = "deleted",
  }) do
    paint(role, "GitSigns" .. kind .. " GitSigns" .. kind .. "Nr")
  end
  groups.GitSignsAddLn = { bg = c.terminal_diff_add }
  groups.GitSignsChangeLn = { bg = c.diff_change }
  groups.GitSignsDeleteLn = { bg = c.terminal_diff_delete }
  paint("subtle", "GitSignsCurrentLineBlame")
  paint("added", "GitSignsAddPreview", { bg = surface })
  paint(
    "deleted",
    "GitSignsDeletePreview GitSignsDeleteVirtLn",
    { bg = surface }
  )
  groups.GitSignsAddInline =
    { fg = c.added, bg = c.editor_diff_add_emphasis, bold = true }
  -- Hunk previews paint the new side of replacements on the added line.
  link("GitSignsAddInline", "GitSignsChangeInline")
  groups.GitSignsChangeLnInline =
    { fg = c.changed, bg = c.editor_diff_change_emphasis, bold = true }
  -- ANSI bright red keeps deleted text legible on its emphasis fill.
  groups.GitSignsDeleteInline =
    { fg = c.ansi[10], bg = c.editor_diff_delete_emphasis, bold = true }
  paint("deleted", "GitSignsTopdelete")
  paint("changed", "GitSignsChangedelete")
  paint("warning", "GitSignsUntracked")

  -- Snacks notifier, dashboard, and indent guides; search uses FzfLua.
  link("Normal", "SnacksNormal SnacksNormalNC SnacksDashboardNormal")
  link("Title", "SnacksWinBar SnacksDashboardTitle")
  link("SnacksWinBar", "SnacksWinBarNC")
  link("FloatShadow", "SnacksBackdrop")
  for severity, role in pairs({
    Info = "info",
    Warn = "warning",
    Error = "error",
    Debug = "string",
    Trace = "number",
  }) do
    paint(
      role,
      "SnacksNotifier" .. severity .. " SnacksNotifierIcon" .. severity
    )
    local quiet = severity == "Debug" or severity == "Trace"
    paint(
      quiet and "terminal_float_border" or role,
      "SnacksNotifierBorder" .. severity
    )
    paint(role, "SnacksNotifierTitle" .. severity, { italic = true })
    link("Diagnostic" .. ({
      Info = "Info",
      Warn = "Warn",
      Error = "Error",
      Debug = "Hint",
      Trace = "Hint",
    })[severity], "SnacksNotifierFooter" .. severity)
  end
  paint("type", "SnacksDashboardDesc SnacksDashboardHeader")
  paint("accent", "SnacksDashboardFile")
  link("NonText", "SnacksDashboardDir")
  paint("muted", "SnacksDashboardFooter", { italic = true })
  paint("keyword", "SnacksDashboardIcon", { bold = true })
  paint("keyword", "SnacksDashboardKey")
  link("SnacksDashboardNormal", "SnacksDashboardTerminal")
  link("Special", "SnacksDashboardSpecial")
  paint("terminal_indent", "SnacksIndent")
  paint("terminal_indent_active", "SnacksIndentScope")
  paint("terminal_ruler", "VirtColumn")
  paint("terminal_ruler_active", "VirtColumnCursorLine")

  -- Pinned context follows the editor through the line-number gutter.
  link("Normal", "TreesitterContext")
  link("LineNr", "TreesitterContextLineNumber")
  groups.TreesitterContextBottom = { underline = true, sp = c.terminal_border }
  link("TreesitterContextBottom", "TreesitterContextLineNumberBottom")

  -- Command UI and diagnostic lists keep transparent main surfaces.
  paint("foreground", "NoiceCmdline")
  paint("member", "NoiceCmdlineIcon", { italic = true })
  paint("keyword", "NoiceCmdlineIconSearch NoiceCmdlinePopupBorderSearch")
  -- NUI uses this for both the input and its separate border/padding window.
  paint("foreground", "NoiceCmdlinePopup", { bg = c.terminal_input })
  link("Normal", "NoiceSplit")
  link("Pmenu", "NoicePopupmenu")
  link("NormalFloat", "NoiceConfirm")
  paint("accent", "NoiceCmdlinePopupBorder")
  paint("terminal_float_border", "NoiceConfirmBorder")
  paint("muted", "NoiceMini", { blend = 0 })
  paint(
    "muted",
    "NoiceFormatProgressDone",
    { bg = options.transparent and "NONE" or c.diff_change }
  )
  paint("muted", "NoiceFormatProgressTodo", { bg = surface })
  link("PmenuSel", "NoicePopupmenuSelected")
  link("FloatBorder", "NoicePopupmenuBorder")
  link("NormalFloat", "WhichKey")
  link("FloatBorder", "WhichKeyBorder")
  paint("type", "WhichKeyGroup")
  paint("subtle", "WhichKeySeparator WhichKeyValue")
  paint("keyword", "WhichKeyDesc")
  paint("foreground", "TroubleNormal", { bg = background })
  link("TroubleNormal", "TroubleNormalNC")
  paint("added", "TroubleText")
  paint(
    "keyword",
    "TroubleCount",
    { bg = options.transparent and "NONE" or c.raised }
  )
  link("NonText", "TroubleIndent")

  -- Package manager, navigation labels, and path/context menus.
  link("NormalFloat", "LazyNormal")
  groups.LazyH1 = { fg = c.background, bg = c.accent, bold = true }
  link("NormalFloat", "MasonNormal")
  paint("accent", "MasonHeader MasonHeading", { bg = surface, bold = true })
  paint(
    "type",
    "MasonHeaderSecondary MasonHighlightBlockBold",
    { bg = surface, bold = true }
  )
  paint("added", "MasonHighlight MasonHighlightBlock", { bg = surface })
  paint("keyword", "MasonHighlightSecondary")
  paint("type", "MasonHighlightBlockSecondary", { bg = surface })
  paint(
    "accent",
    "MasonHighlightBlockBoldSecondary",
    { bg = surface, bold = true }
  )
  paint("subtle", "MasonMuted MasonMutedBlock", { bg = surface })
  groups.MasonMutedBlockBold = { fg = c.background, bg = c.accent, bold = true }
  paint("error", "MasonError")
  paint("subtle", "FlashBackdrop")
  paint("added", "FlashLabel", { bg = background, bold = true })
  link("Search", "FlashMatch")
  link("CurSearch", "FlashCurrent")
  link("NormalFloat", "FlashPrompt")
  groups.DropBarMenuHoverEntry = { bg = c.terminal_hover }
  link("DropBarMenuHoverEntry", "DropBarMenuHoverIcon")
  groups.DropBarMenuHoverSymbol = { bold = true }
  paint("comment", "DropBarIconUISeparator")

  -- Tool windows can share the editor surface while native floats stay opaque.
  if options.float_style == "editor" then
    groups.MenuFloatTitle = { fg = c.accent, bold = true }
    groups.ToolFloatBorder = { fg = c.terminal_float_border }
    groups.DocScrollThumb = { fg = c.accent }
    link("Normal", [[
      LazyNormal MasonNormal DapUIFloatNormal NoicePopup WhichKey WhichKeyNormal
      DropBarMenuNormalFloat NeoTreeFloatNormal NoiceCmdlinePopup NoiceConfirm
      NoiceFormatConfirm FlashPrompt
    ]])
    link("ToolFloatBorder", [[
      NoicePopupBorder WhichKeyBorder DropBarMenuFloatBorder NeoTreeFloatBorder
      NoiceCmdlinePopupBorder NoiceConfirmBorder DiagnosticFloatBorder
      GitSignsPreviewBorder NoiceDocBorder SnacksInputBorder
    ]])
    link("MenuFloatTitle", [[
      WhichKeyTitle NeoTreeFloatTitle NoiceCmdlinePopupTitleCmdline
      NoiceCmdlinePopupTitleIncRename NoiceConfirmTitle SnacksInputTitle
    ]])
    link("BlinkCmpMenuSelection", "NoiceFormatConfirmDefault")
    groups.DropBarMenuHoverEntry = { bg = c.terminal_float_selection }
  end

  if options.winbar then
    paint("foreground", "WinBar DropBarKindFile", { bg = "NONE" })
    paint("muted", "WinBarNC NeoTreeStatusLineNC", { bg = "NONE" })
    paint("type", "DropBarIconKindFolder", { bg = "NONE" })
    paint("string", "DropBarKindDir", { bg = "NONE" })
    groups.SplitInactiveLine = { bg = "NONE" }
    link("LineNr", "SplitInactiveNumber")
    paint("accent", "SplitMark", { bold = true })
    paint("foreground", "SplitFile", { bg = c.terminal_raised, bold = true })
    paint("subtle", "SplitQuiet")
    paint("warning", "SplitEdit", { bold = true })
  end

  return groups
end

return M
