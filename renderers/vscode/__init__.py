"""Render a native VS Code theme and the optional Direction D background."""

import base64
import io
import json
from pathlib import Path
import re
import zipfile

import theme_source

VERSION = "0.1.14"
EXPORT_DIR = "vscode"
_EXTENSION_DIR = Path(__file__).resolve().parent / "extension"

# Direction D's application chrome is local to this adapter. Keep its native
# theme and optional stylesheet in agreement without changing shared colors.
D_CHROME = {
    "TITLEBAR": "#30365E",
    "TABS": "#28355D",
    "SCROLLBAR": "#A6B6E042",
    "SCROLLBAR_ACTIVE": "#B5C5EE8C",
    "SIDEBAR_TITLE": "#303C63",
    "HOVER": "#A8A2EC1C",
    "SELECTION": "#9DA9FF30",
    "INACTIVE_SELECTION": "#9DA9FF18",
    "FOCUS": "#9DA9FF24",
    "DROP": "#9DA9FF40",
    "INLAY_HINT": "#BBC0DA",
    "INLINE_CODE": "#464A6C",
    "PREVIEW_BADGE": "#6A6196",
    "MATCH_TINT": "#C9A1FE33",
    "FIND_RANGE": "#C9A1FE13",
    "FIND_MARKER": "#C9A1FEA6",
    "FIND_BORDER": "#00000000",
    "PEEK_MATCH": "#302357D9",
    "PEEK_RESULT_MATCH": "#C9A1FE50",
    "TREE_GUIDE": "#B1B6D040",
    "TREE_INACTIVE_GUIDE": "#B1B6D01F",
    "TREE_STICKY_BORDER": "#A7A1CF3B",
    "EXTENSION_NOTICE": "#363960",
    "EXTENSION_NOTICE_BORDER": "#A7A1CF52",
    "CHAT_INPUT": "#404B71",
    "FLOATING_SURFACE": "#3D4063",
    "FLOATING_TINT_TOP": "#C9A1FE2E",
    "FLOATING_TINT_BOTTOM": "#9DA9FF2E",
    "FLOATING_TITLE_TOP": "#C9A1FE26",
    "FLOATING_TITLE_BOTTOM": "#9DA9FF14",
    "FLOATING_TITLE_BORDER": "#B4B6E23B",
    "FLOATING_TITLE_FOREGROUND": "#DFDEF6",
    "FLOATING_INPUT": "#303453",
    "FLOATING_INPUT_BORDER": "#5A5C7C",
    "FLOATING_BORDER": "#6E6A92",
}

# Native workbench keys grouped by their Direction D color role.
_NATIVE_CHROME_ROLES = {
    "TITLEBAR": (
        "titleBar.activeBackground",
        "titleBar.inactiveBackground",
    ),
    "TABS": (
        "editorGroupHeader.tabsBackground",
        "editorGroupHeader.noTabsBackground",
        "tab.inactiveBackground",
        "tab.unfocusedInactiveBackground",
    ),
    "SCROLLBAR": (
        "scrollbarSlider.background",
        "minimapSlider.background",
    ),
    "SCROLLBAR_ACTIVE": (
        "scrollbarSlider.activeBackground",
        "minimapSlider.activeBackground",
    ),
    "SIDEBAR_TITLE": (
        "sideBarTitle.background",
        "multiDiffEditor.headerBackground",
    ),
    "HOVER": (
        "list.hoverBackground",
        "settings.rowHoverBackground",
        "toolbar.hoverBackground",
        "modernActivityBarItem.hoverBackground",
        "modernTab.hoverBackground",
        "modernEditorTab.hoverBackground",
        "modernEditorTab.hoverActionBackground",
        "modernEditorTab.activeHoverActionBackground",
        "tab.hoverBackground",
        "tab.unfocusedHoverBackground",
        "inputOption.hoverBackground",
        "radio.inactiveHoverBackground",
        "commandCenter.activeBackground",
        "menubar.selectionBackground",
        "statusBarItem.hoverBackground",
        "statusBarItem.compactHoverBackground",
        "statusBarItem.prominentHoverBackground",
        "statusBarItem.remoteHoverBackground",
        "statusBarItem.offlineHoverBackground",
        "statusBarItem.errorHoverBackground",
        "statusBarItem.warningHoverBackground",
        "notebook.cellHoverBackground",
        "notebook.cellStatusBarItemHoverBackground",
        "editor.hoverHighlightBackground",
        "terminal.hoverHighlightBackground",
        "editorStickyScrollHover.background",
        "terminalStickyScrollHover.background",
        "chat.requestBubbleHoverBackground",
        "agentsNewSessionButton.hoverBackground",
    ),
    "SELECTION": (
        "list.activeSelectionBackground",
        "menu.selectionBackground",
        "quickInputList.focusBackground",
        "editorActionList.focusBackground",
        "peekViewResult.selectionBackground",
        "settings.focusedRowBackground",
        "toolbar.activeBackground",
        "actionBar.toggledBackground",
        "activityBar.activeBackground",
        "activityBarTop.activeBackground",
        "modernActivityBarItem.activeBackground",
        "modernTab.activeBackground",
        "modernEditorTab.activeBackground",
        "modernEditorTab.activeHoverBackground",
        "modernEditorTab.activeActionBackground",
        "modernEditorTab.selectedActionBackground",
        "tab.activeBackground",
        "tab.selectedBackground",
        "inputOption.activeBackground",
        "radio.activeBackground",
        "statusBarItem.activeBackground",
        "notebook.selectedCellBackground",
        "selection.background",
        "terminal.selectionBackground",
    ),
    "INACTIVE_SELECTION": (
        "list.inactiveSelectionBackground",
        "tab.unfocusedActiveBackground",
        "editor.inactiveSelectionBackground",
        "terminal.inactiveSelectionBackground",
    ),
    "FOCUS": (
        "list.focusBackground",
        "list.inactiveFocusBackground",
        "notebook.focusedCellBackground",
    ),
    "DROP": (
        "list.dropBackground",
        "editorGroup.dropBackground",
        "sideBar.dropBackground",
        "panelSection.dropBackground",
        "terminal.dropBackground",
    ),
    "INLAY_HINT": ("editorInlayHint.foreground",),
    "INLINE_CODE": ("textCodeBlock.background", "textPreformat.background"),
    "MATCH_TINT": (
        "searchEditor.findMatchBackground",
        "editor.linkedEditingBackground",
    ),
    "FIND_RANGE": ("editor.findRangeHighlightBackground",),
    "FIND_MARKER": ("editorOverviewRuler.findMatchForeground", "minimap.findMatchHighlight"),
    "FIND_BORDER": (
        "editor.findMatchBorder",
        "editor.findMatchHighlightBorder",
        "editor.findRangeHighlightBorder",
        "peekViewEditor.matchHighlightBorder",
        "searchEditor.findMatchBorder",
    ),
    # Peek keeps syntax colors in the editor and uses light text in the list.
    "PEEK_MATCH": ("peekViewEditor.matchHighlightBackground",),
    "PEEK_RESULT_MATCH": ("peekViewResult.matchHighlightBackground",),
    "TREE_GUIDE": ("tree.indentGuidesStroke", "editorIndentGuide.background1"),
    "TREE_INACTIVE_GUIDE": ("tree.inactiveIndentGuidesStroke",),
    "TREE_STICKY_BORDER": (
        "sideBarStickyScroll.border",
        "panelStickyScroll.border",
    ),
    "FLOATING_SURFACE": (
        "welcomePage.tileBackground",
        "editorWidget.background",
        "editorSuggestWidget.background",
        "editorHoverWidget.background",
        "editorHoverWidget.statusBarBackground",
        "quickInput.background",
        "quickInputTitle.background",
        "dropdown.listBackground",
        "menu.background",
        "notifications.background",
        "notificationCenterHeader.background",
        "peekViewEditor.background",
        "peekViewResult.background",
        "peekViewTitle.background",
        "button.secondaryBackground",
        "terminalStickyScroll.background",
        "editorActionList.background",
        "editorMarkerNavigation.background",
        "listFilterWidget.background",
        "debugToolBar.background",
        "statusBarItem.prominentBackground",
    ),
    "FLOATING_INPUT": (
        "input.background",
        "dropdown.background",
        "settings.textInputBackground",
        "settings.dropdownBackground",
    ),
    "FLOATING_INPUT_BORDER": (
        "input.border",
        "dropdown.border",
        "keybindingLabel.border",
        "settings.textInputBorder",
        "settings.dropdownBorder",
    ),
    "FLOATING_BORDER": (
        "keybindingLabel.bottomBorder",
        "menu.border",
        "editorWidget.border",
        "editorSuggestWidget.border",
        "editorHoverWidget.border",
        "notifications.border",
        "notificationToast.border",
        "widget.border",
        "pickerGroup.border",
        "debugToolBar.border",
        "multiDiffEditor.border",
    ),
}


def _json(data: object) -> bytes:
    return (json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode()


def _hover_on(background: str) -> str:
    """Composite the hover tint for controls that replace their base fill."""
    tint = bytes.fromhex(D_CHROME["HOVER"][1:])
    base = bytes.fromhex(background[1:])
    opacity = tint[3] / 255
    remaining = (1 - opacity) * (base[3] / 255 if len(base) == 4 else 1)
    alpha = opacity + remaining
    rgb = bytes(
        round((overlay * opacity + channel * remaining) / alpha)
        for channel, overlay in zip(base[:3], tint[:3], strict=True)
    )
    return "#" + rgb.hex().upper() + (f"{round(alpha * 255):02X}" if alpha < 1 else "")


def _workbench_colors(
    colors: dict[str, str], ansi: list[str]
) -> dict[str, str]:
    """Map native workbench roles; the stylesheet adds gradients separately."""
    roles = {
        "editor_current_line": ("editor.lineHighlightBackground",),
        "editor_completion_selection": ("editorSuggestWidget.selectedBackground",),
        "editor_find_current": ("editor.findMatchBackground",),
        "editor_emphasis_text": (
            "editor.findMatchHighlightForeground", "editorBracketMatch.foreground",
        ),
        "keyword": ("editorStickyScroll.border",),
        "background": (
            "editor.findMatchForeground",
            "editor.background",
            "editorStickyScroll.background",
            "editorStickyScrollGutter.background",
            "editorGroup.emptyBackground",
            "editorGutter.background",
            "terminal.background",
            "notebook.editorBackground",
            "minimap.background",
        ),
        "foreground": (
            "foreground",
            "editor.foreground",
            "terminal.foreground",
            "tab.activeForeground",
            "list.activeSelectionForeground",
            "list.inactiveSelectionForeground",
            "list.hoverForeground",
            "input.foreground",
            "inputOption.activeForeground",
            "radio.activeForeground",
            "keybindingLabel.foreground",
            "statusBarItem.offlineForeground",
            "statusBarItem.warningForeground",
            "statusBarItem.errorForeground",
            "dropdown.foreground",
            "menu.foreground",
            "button.foreground",
            "editorWidget.foreground",
            "editorSuggestWidget.foreground",
            "editorHoverWidget.foreground",
            "quickInput.foreground",
            "notifications.foreground",
            "descriptionForeground",
            "settings.headerForeground",
        ),
        "surface": (
            "sideBar.background",
            "activityBar.background",
            "panel.background",
            "statusBar.background",
            "statusBar.noFolderBackground",
            "statusBar.debuggingBackground",
            "notebook.cellEditorBackground",
            "breadcrumb.background",
            "sideBarStickyScroll.background",
            "panelStickyScroll.background",
        ),
        "raised": (
            "sideBarSectionHeader.background",
            "panelSectionHeader.background",
        ),
        "border": (
            "sideBar.border",
            "panel.border",
            "statusBar.border",
            "titleBar.border",
            "editorGroup.border",
            "editorGroupHeader.tabsBorder",
            "tab.border",
            "notebook.cellBorderColor",
            "notebook.inactiveFocusedCellBorder",
            "notebook.inactiveSelectedCellBorder",
            "notebook.outputContainerBorderColor",
        ),
        "muted": (
            "sideBar.foreground",
            "sideBarTitle.foreground",
            "sideBarSectionHeader.foreground",
            "activityBar.inactiveForeground",
            "tab.inactiveForeground",
            "tab.unfocusedActiveForeground",
            "tab.unfocusedInactiveForeground",
            "statusBar.foreground",
            "statusBar.noFolderForeground",
            "statusBar.debuggingForeground",
            "titleBar.activeForeground",
            "titleBar.inactiveForeground",
            "panelTitle.inactiveForeground",
            "breadcrumb.foreground",
            "editorSuggestWidgetStatus.foreground",
            "button.secondaryForeground",
            "terminalCursor.foreground",
            "gitDecoration.ignoredResourceForeground",
        ),
        "subtle": (
            "editorLineNumber.foreground",
            "editorWhitespace.foreground",
            "editorRuler.foreground",
            "disabledForeground",
            "input.placeholderForeground",
            "editor.placeholder.foreground",
            "terminalCommandDecoration.defaultBackground",
        ),
        "accent": (
            "focusBorder",
            "inputOption.activeBorder",
            "radio.activeBorder",
            "list.dropBetweenBackground",
            "editorCursor.foreground",
            "editorLineNumber.activeForeground",
            "activityBar.foreground",
            "activityBar.activeBorder",
            "tab.activeBorderTop",
            "panelTitle.activeBorder",
            "panelTitle.activeForeground",
            "breadcrumb.activeSelectionForeground",
            "breadcrumb.focusForeground",
            "list.highlightForeground",
            "list.focusHighlightForeground",
            "list.focusOutline",
            "list.activeSelectionIconForeground",
            "editorSuggestWidget.highlightForeground",
            "textLink.foreground",
            "textLink.activeForeground",
            "pickerGroup.foreground",
            "progressBar.background",
            "notebook.focusedCellBorder",
            "notebook.focusedEditorBorder",
            "notebook.cellInsertionIndicator",
            "peekView.border",
            "settings.modifiedItemIndicator",
            "activityBarBadge.background",
            "badge.background",
        ),
        "selection": ("button.background",),
        "search": (
            "inputValidation.warningBackground",
            "statusBarItem.warningBackground",
        ),
        "diff_delete": (
            "inputValidation.errorBackground",
            "statusBarItem.errorBackground",
            "statusBarItem.offlineBackground",
        ),
        "error": (
            "errorForeground",
            "editorError.foreground",
            "list.errorForeground",
            "editorGutter.deletedBackground",
            "gitDecoration.deletedResourceForeground",
            "gitDecoration.conflictingResourceForeground",
            "terminalCommandDecoration.errorBackground",
            "debugIcon.stopForeground",
            "inputValidation.errorBorder",
        ),
        "warning": (
            "editorWarning.foreground",
            "list.warningForeground",
            "editorLightBulb.foreground",
            "inputValidation.warningBorder",
            "gitDecoration.untrackedResourceForeground",
        ),
        "info": (
            "editorInfo.foreground",
            "inputValidation.infoBorder",
            "editorGutter.modifiedBackground",
            "gitDecoration.modifiedResourceForeground",
        ),
        "hint": ("editorHint.foreground", "debugIcon.startForeground"),
        "added": (
            "editorGutter.addedBackground",
            "gitDecoration.addedResourceForeground",
            "terminalCommandDecoration.successBackground",
        ),
    }
    result = {
        "activityBarBadge.foreground": colors["background"],
        "badge.foreground": colors["background"],
        "editorCursor.background": colors["background"],
        "terminalCursor.background": colors["background"],
        "editor.findMatchHighlightBackground": colors["keyword"] + "66",
        "editor.selectionBackground": "#5B80FF66",
        "editor.selectionHighlightBackground": colors["selection"] + "66",
        "editor.wordHighlightTextBackground": colors["selection"] + "66",
        # Match Neovim on the current line and limit shifts across the gradient.
        "editor.wordHighlightBackground": "#3F5895CC",
        "editor.wordHighlightStrongBackground": "#1E7170CC",
        "editorSuggestWidget.focusHighlightForeground": "#E1D6FF",
        "editor.inlineValuesBackground": colors["accent"] + "24",
        "editor.stackFrameHighlightBackground": colors["hint"] + "30",
        "editorGutter.addedSecondaryBackground": colors["added"] + "80",
        "editorGutter.modifiedSecondaryBackground": colors["info"] + "80",
        "editorGutter.deletedSecondaryBackground": colors["error"] + "80",
        "minimap.errorHighlight": colors["error"] + "B3",
        "keybindingLabel.background": colors["accent"] + "1C",
        "editorOverviewRuler.errorForeground": colors["error"] + "B0",
        "editorOverviewRuler.warningForeground": colors["warning"] + "B0",
        "editorOverviewRuler.infoForeground": colors["info"] + "B0",
        "sideBarStickyScroll.shadow": "#00000000",
        "editorStickyScroll.shadow": "#00000000",
        "panelStickyScroll.shadow": "#00000000",
        "commandCenter.background": "#B0A6DC16",
        "commandCenter.border": "#A7A1CF3B",
        "scrollbar.shadow": "#00000000",
        "editorOverviewRuler.background": "#00000000",
        "diffEditor.insertedLineBackground": colors["diff_add"] + "99",
        "diffEditor.removedLineBackground": colors["diff_delete"] + "99",
        "diffEditor.insertedTextBackground": "#00C48347",
        "diffEditor.removedTextBackground": "#FF557557",
        "diffEditor.diagonalFill": colors["border"] + "66",
        "diffEditor.moveActive.border": colors["keyword"] + "B3",
        # VS Code also paints reference labels with these graph colors.
        "scmGraph.foreground1": colors["info"],
        "scmGraph.foreground2": colors["keyword"],
        "scmGraph.foreground3": colors["hint"],
        "scmGraph.historyItemBaseRefColor": colors["accent"],
        "inputValidation.infoBackground": colors["diff_change"],
        "notebook.outputContainerBackgroundColor": colors["background"],
        "editorBracketMatch.background": colors["function"] + "52",
        "editorBracketMatch.border": colors["function"] + "CC",
        "editorIndentGuide.activeBackground1": colors["accent"] + "99",
        "widget.shadow": "#00000050",
    }
    ansi_names = (
        "Black",
        "Red",
        "Green",
        "Yellow",
        "Blue",
        "Magenta",
        "Cyan",
        "White",
        "BrightBlack",
        "BrightRed",
        "BrightGreen",
        "BrightYellow",
        "BrightBlue",
        "BrightMagenta",
        "BrightCyan",
        "BrightWhite",
    )
    result.update(
        ("terminal.ansi" + name, color)
        for name, color in zip(ansi_names, ansi, strict=True)
    )
    result.update(
        (f"editorBracketHighlight.foreground{index}", colors["muted"])
        for index in range(1, 7)
    )
    role_colors = colors | D_CHROME
    for role, names in (roles | _NATIVE_CHROME_ROLES).items():
        for name in names:
            if name in result:
                raise ValueError(f"duplicate workbench color: {name}")
            result[name] = role_colors[role]
    for hover, base in (
        ("button.hoverBackground", "button.background"),
        ("button.secondaryHoverBackground", "button.secondaryBackground"),
        ("welcomePage.tileHoverBackground", "welcomePage.tileBackground"),
        ("scrollbarSlider.hoverBackground", "scrollbarSlider.background"),
        ("minimapSlider.hoverBackground", "minimapSlider.background"),
    ):
        result[hover] = _hover_on(result[base])
    return result


def color_theme(
    colors: dict[str, str], ansi: list[str], rules: list[theme_source.TokenRule]
) -> bytes:
    """Render the standalone native theme."""
    return _native_theme(colors, _workbench_colors(colors, ansi), rules)


def _native_theme(
    colors: dict[str, str],
    workbench: dict[str, str],
    rules: list[theme_source.TokenRule],
) -> bytes:
    """Keep TextMate rules intact and give semantic symbols the same roles."""
    semantic_roles = {
        "namespace": "namespace_reference",
        "type": "type_reference",
        "class": "type_reference",
        "interface": "type_reference",
        "struct": "type_reference",
        "enum": "type_reference",
        "typeParameter": "type_reference",
        "function": "function_reference",
        "method": "function_reference",
        "variable": "variable_reference",
        "parameter": "parameter_reference",
        "property": "field_reference",
        "enumMember": "member_reference",
        "keyword": "keyword",
        "operator": "operator",
        "string": "string",
        "number": "number",
        "regexp": "regexp",
        "decorator": "decorator",
        "macro": "preprocessor",
        "selfParameter": "builtin_variable",
        "clsParameter": "builtin_variable",
        "intrinsic": "builtin_type",
        "module": "namespace_reference",
        "magicFunction": "function_reference",
        "builtinConstant": "constant",
        "parenthesis": "punctuation",
        "curlybrace": "punctuation",
        "bracket": "punctuation",
        "colon": "punctuation",
        "semicolon": "punctuation",
        "arrow": "operator",
    }
    semantic: dict[str, object] = {
        token: {"foreground": colors[role], "fontStyle": ""}
        for token, role in semantic_roles.items()
    }
    for token in (
        "type",
        "class",
        "interface",
        "struct",
        "enum",
        "typeParameter",
    ):
        for modifier in ("declaration", "definition"):
            semantic[f"{token}.{modifier}"] = colors["type_declaration"]
    for modifier in ("declaration", "definition"):
        semantic[f"enumMember.{modifier}"] = colors["member_declaration"]
    semantic["comment"] = {"foreground": colors["comment"], "italic": True}
    semantic["*.deprecated"] = {"strikethrough": True}
    return _json(
        {
            "$schema": "vscode://schemas/color-theme",
            "name": "Iris Nocturne",
            "type": "dark",
            "semanticHighlighting": True,
            "colors": workbench,
            "tokenColors": rules,
            "semanticTokenColors": semantic,
        }
    )


def _vsix(theme: bytes, stylesheet: bytes, settings: bytes) -> bytes:
    """Package the theme and local background manager reproducibly."""
    manifest = {
        "name": "iris-nocturne",
        "displayName": "Iris Nocturne",
        "description": "A blue-violet dark theme inspired by Neon Noir.",
        "version": VERSION,
        "publisher": "protagonist",
        "license": "MIT",
        "engines": {"vscode": "^1.90.0"},
        "categories": ["Themes"],
        "icon": "images/icon.png",
        "main": "./background/extension.js",
        "extensionKind": ["ui"],
        "activationEvents": ["onStartupFinished"],
        "contributes": {
            "commands": [
                {"command": "irisNocturne." + command,
                 "title": "Iris Nocturne: " + title}
                for command, title in (
                    ("enableGradient", "Enable Gradient"),
                    ("disableGradient", "Disable Gradient"),
                    ("restoreAppearance", "Restore Previous Appearance"),
                    ("reapplyBackground", "Reapply Background"),
                )
            ],
            "configuration": {
                "title": "Iris Nocturne",
                "properties": {
                    "irisNocturne.customCssImports": {
                        "type": "array", "items": {"type": "string"},
                        "default": [], "scope": "machine",
                        "description": "CSS URLs migrated from the legacy loader. Run Reapply Background after changes.",
                    },
                },
            },
            "themes": [
                {
                    "label": "Iris Nocturne",
                    "uiTheme": "vs-dark",
                    "path": "./themes/iris-nocturne-color-theme.json",
                }
            ]
        },
    }
    vsix_manifest = f'''<?xml version="1.0" encoding="utf-8"?>
<PackageManifest Version="2.0.0" xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011">
  <Metadata>
    <Identity Language="en-US" Id="iris-nocturne" Version="{VERSION}" Publisher="protagonist"/>
    <DisplayName>Iris Nocturne</DisplayName>
    <Description xml:space="preserve">A blue-violet dark theme inspired by Neon Noir.</Description>
    <Tags>theme,dark</Tags><Categories>Themes</Categories>
    <Properties><Property Id="Microsoft.VisualStudio.Code.Engine" Value="^1.90.0"/></Properties>
    <License>extension/LICENSE</License>
    <Icon>extension/images/icon.png</Icon>
  </Metadata>
  <Installation><InstallationTarget Id="Microsoft.VisualStudio.Code"/></Installation>
  <Dependencies/>
  <Assets>
    <Asset Type="Microsoft.VisualStudio.Code.Manifest" Path="extension/package.json" Addressable="true"/>
    <Asset Type="Microsoft.VisualStudio.Services.Content.Details" Path="extension/README.md" Addressable="true"/>
    <Asset Type="Microsoft.VisualStudio.Services.Content.License" Path="extension/LICENSE" Addressable="true"/>
    <Asset Type="Microsoft.VisualStudio.Services.Icons.Default" Path="extension/images/icon.png" Addressable="true"/>
  </Assets>
</PackageManifest>
'''
    content_types = """<?xml version="1.0" encoding="utf-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="json" ContentType="application/json"/>
  <Default Extension="css" ContentType="text/css"/>
  <Default Extension="js" ContentType="application/javascript"/>
  <Default Extension="png" ContentType="image/png"/>
  <Default Extension="md" ContentType="text/markdown"/>
  <Default Extension="vsixmanifest" ContentType="text/xml"/>
  <Default Extension="" ContentType="text/plain"/>
</Types>
"""
    files = {
        "[Content_Types].xml": content_types.encode(),
        "extension.vsixmanifest": vsix_manifest.encode(),
        "extension/package.json": _json(manifest),
        "extension/themes/iris-nocturne-color-theme.json": theme,
        "extension/background/iris-nocturne.css": stylesheet,
        **{
            "extension/background/" + name: (_EXTENSION_DIR / name).read_bytes()
            for name in (
                "extension.js", "background.js", "settings-text.js",
                "managed-appearance.json",
            )
        },
        "extension/background/settings.example.json": settings,
        "extension/images/icon.png": (_EXTENSION_DIR / "icon.png").read_bytes(),
        "extension/README.md": (
            theme_source.THEME_DIR / "docs/vscode.md"
        ).read_bytes(),
        "extension/LICENSE": (theme_source.THEME_DIR / "LICENSE").read_bytes(),
    }
    buffer = io.BytesIO()
    with zipfile.ZipFile(
        buffer, "w", compression=zipfile.ZIP_DEFLATED
    ) as archive:
        for name, data in files.items():
            entry = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            entry.compress_type = zipfile.ZIP_DEFLATED
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, data)
    return buffer.getvalue()


def resources(
    colors: dict[str, str], ansi: list[str], rules: list[theme_source.TokenRule]
) -> dict[str, bytes]:
    """Bundle optional CSS in the VSIX and also export inspectable resources."""
    workbench = _workbench_colors(colors, ansi)
    theme = _native_theme(colors, workbench, rules)
    image = theme_source.THEME_DIR / "assets/backgrounds/iris-nocturne-dark.png"
    template = _EXTENSION_DIR / "iris-nocturne.css"
    image_url = "data:image/png;base64," + base64.b64encode(
        image.read_bytes()
    ).decode("ascii")
    tokens = D_CHROME | workbench | {"BACKGROUND_IMAGE": image_url}
    css = re.sub(
        r"\{\{([\w.]+)\}\}",
        lambda match: tokens[match[1]],
        template.read_text(encoding="utf-8"),
    )
    appearance = json.loads(
        (_EXTENSION_DIR / "managed-appearance.json").read_text(encoding="utf-8")
    )
    settings = {"workbench.colorTheme": "Iris Nocturne", **appearance}
    stylesheet = css.encode()
    settings_bytes = _json(settings)
    return {
        f"{EXPORT_DIR}/iris-nocturne-color-theme.json": theme,
        f"{EXPORT_DIR}/iris-nocturne.vsix": _vsix(
            theme, stylesheet, settings_bytes
        ),
        f"{EXPORT_DIR}/iris-nocturne.css": stylesheet,
        f"{EXPORT_DIR}/settings.example.json": settings_bytes,
    }
