"""Check VS Code's package contract and shared syntax/semantic behavior."""

import hashlib
import io
import json
from pathlib import Path
import re
import shutil
import struct
import subprocess
import tempfile
import unittest
from unittest import mock
import xml.etree.ElementTree as element_tree
import zipfile

from generator import PROJECT_ROOT
from generator.source import load_dark_theme
from renderers import vscode

EXTENSION_DIR = PROJECT_ROOT / "ports/vscode/extension"


class VscodeTest(unittest.TestCase):
    def setUp(self):
        self.palette, self.rules = load_dark_theme()
        self.outputs = vscode.resources(
            self.palette["colors"], self.palette["ansi"], self.rules
        )

    def test_vsix_installs_the_same_theme_and_bundles_the_background_manager(
        self,
    ):
        package = self.outputs[f"{vscode.EXPORT_DIR}/iris-nocturne.vsix"]
        self.assertEqual(
            package,
            vscode.resources(
                self.palette["colors"], self.palette["ansi"], self.rules
            )[f"{vscode.EXPORT_DIR}/iris-nocturne.vsix"],
        )
        with zipfile.ZipFile(io.BytesIO(package)) as archive:
            manifest = json.loads(archive.read("extension/package.json"))
            (contribution,) = manifest["contributes"]["themes"]
            path = "extension/" + contribution["path"].removeprefix("./")
            theme = archive.read(path)
            self.assertEqual(
                theme,
                vscode.color_theme(
                    self.palette["colors"], self.palette["ansi"], self.rules
                ),
            )
            self.assertEqual(
                theme,
                self.outputs[
                    f"{vscode.EXPORT_DIR}/iris-nocturne-color-theme.json"
                ],
            )
            xml = element_tree.fromstring(
                archive.read("extension.vsixmanifest")
            )
            identity = xml.find("{*}Metadata/{*}Identity")
            if identity is None:
                self.fail("VSIX manifest is missing its Identity element")
            self.assertEqual(identity.attrib["Version"], manifest["version"])
            self.assertEqual(
                identity.attrib["Publisher"], manifest["publisher"]
            )
            self.assertEqual(manifest["main"], "./background/extension.js")
            self.assertEqual(manifest["extensionKind"], ["ui"])
            for filename in (
                "extension.js",
                "background.js",
                "settings-text.js",
                "managed-appearance.json",
            ):
                self.assertEqual(
                    archive.read("extension/background/" + filename),
                    (EXTENSION_DIR / filename).read_bytes(),
                )
            self.assertNotIn("browser", manifest)
            self.assertEqual(
                manifest["activationEvents"], ["onStartupFinished"]
            )
            self.assertEqual(
                set(manifest["contributes"]),
                {"themes", "commands", "configuration"},
            )
            self.assertEqual(len(manifest["contributes"]["commands"]), 4)
            icon_path = "extension/" + manifest["icon"]
            icon = archive.read(icon_path)
            self.assertEqual(
                icon,
                (EXTENSION_DIR / "icon.png").read_bytes(),
            )
            self.assertEqual(icon[:8], b"\x89PNG\r\n\x1a\n")
            self.assertEqual(struct.unpack(">II", icon[16:24]), (256, 256))
            self.assertEqual(xml.findtext("{*}Metadata/{*}Icon"), icon_path)
            self.assertTrue(
                any(
                    asset.attrib.get("Type")
                    == "Microsoft.VisualStudio.Services.Icons.Default"
                    and asset.attrib.get("Path") == icon_path
                    for asset in xml.findall("{*}Assets/{*}Asset")
                )
            )
            self.assertEqual(
                archive.read("extension/background/iris-nocturne.css"),
                self.outputs[f"{vscode.EXPORT_DIR}/iris-nocturne.css"],
            )
            self.assertEqual(
                archive.read("extension/background/iris-nocturne-dark.png"),
                self.outputs[f"{vscode.EXPORT_DIR}/iris-nocturne-dark.png"],
            )
            settings = archive.read(
                "extension/background/settings.example.json"
            )
            self.assertEqual(
                settings,
                self.outputs[f"{vscode.EXPORT_DIR}/settings.example.json"],
            )
            readme = archive.read("extension/README.md")
            self.assertEqual(
                readme,
                (PROJECT_ROOT / "ports/vscode/README.md").read_bytes(),
            )
            self.assertIn("Iris Nocturne: Enable Gradient", readme.decode())
            content_types = element_tree.fromstring(
                archive.read("[Content_Types].xml")
            )
            self.assertTrue(
                any(
                    entry.attrib.get("Extension") == "css"
                    and entry.attrib.get("ContentType") == "text/css"
                    for entry in content_types
                )
            )
            self.assertTrue(
                any(
                    entry.attrib.get("Extension") == "png"
                    and entry.attrib.get("ContentType") == "image/png"
                    for entry in content_types
                )
            )

    @unittest.skipUnless(
        shutil.which("node"), "Node.js is required for background transactions"
    )
    def test_background_transactions_and_recovery(self):
        result = subprocess.run(
            [
                "node",
                "--test",
                "background_test.cjs",
                "extension_test.cjs",
                "settings_text_test.cjs",
            ],
            cwd=Path(__file__).resolve().parent,
            capture_output=True,
            check=False,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_package_rejects_unscoped_or_invalid_managed_settings(self):
        with tempfile.TemporaryDirectory() as directory:
            extension = shutil.copytree(EXTENSION_DIR, Path(directory) / "ext")
            path = extension / "managed-appearance.json"
            valid = json.loads(path.read_text())
            key = "workbench.colorCustomizations"
            scope = "[Iris Nocturne]"
            colors = valid[key][scope]
            missing = colors.copy()
            del missing["terminal.background"]
            for data in (
                [],
                valid | {"workbench.colorTheme": "Another theme"},
                valid | {"window.titleBarStyle": "native"},
                valid | {key: {"[Another theme]": colors}},
                valid | {key: {scope: missing}},
                valid | {key: {scope: colors | {"terminal.background": 1}}},
                valid
                | {key: {scope: colors | {"editor.foreground": "#00000000"}}},
            ):
                path.write_text(json.dumps(data))
                with (
                    self.subTest(data=data),
                    mock.patch.object(vscode, "_EXTENSION_DIR", extension),
                    self.assertRaisesRegex(ValueError, "managed-appearance"),
                ):
                    vscode.resources(
                        self.palette["colors"], self.palette["ansi"], self.rules
                    )

    def test_semantic_rules_preserve_categories_and_declaration_roles(self):
        colors = {
            role: f"#{index:06X}"
            for index, role in enumerate(self.palette["colors"], start=1)
        }
        outputs = vscode.resources(colors, self.palette["ansi"], self.rules)
        theme = json.loads(
            outputs[f"{vscode.EXPORT_DIR}/iris-nocturne-color-theme.json"]
        )
        tokens = theme["tokenColors"]
        self.assertEqual(tokens[: len(self.rules)], self.rules)
        self.assertEqual(
            [(r["scope"], r["settings"]) for r in tokens[len(self.rules) :]],
            [
                ("comment.warning", {"foreground": colors["warning"]}),
                ("comment.hint", {"foreground": colors["hint"]}),
            ],
        )
        self.assertTrue(theme["semanticHighlighting"])
        semantics = theme["semanticTokenColors"]
        for token, role in {
            "function": "function_reference",
            "method": "function_reference",
            "variable": "variable_reference",
            "parameter": "parameter_reference",
            "property": "field_reference",
            "namespace": "namespace_reference",
            "type": "type_reference",
            "class": "type_reference",
            "interface": "type_reference",
            "struct": "type_reference",
            "enum": "type_reference",
            "typeParameter": "type_reference",
            "enumMember": "member_reference",
        }.items():
            with self.subTest(token=token):
                self.assertEqual(semantics[token]["foreground"], colors[role])
                self.assertEqual(semantics[token]["fontStyle"], "")
        for role, tokens in {
            "type_declaration": (
                "type",
                "class",
                "interface",
                "struct",
                "enum",
                "typeParameter",
            ),
            "member_declaration": ("enumMember",),
        }.items():
            for token in tokens:
                for modifier in ("declaration", "definition"):
                    selector = f"{token}.{modifier}"
                    with self.subTest(selector=selector):
                        self.assertEqual(semantics[selector], colors[role])
        self.assertNotIn("variable.readonly", semantics)
        self.assertNotIn("function.defaultLibrary", semantics)
        self.assertNotIn("parameter.declaration", semantics)
        self.assertEqual(semantics["*.deprecated"], {"strikethrough": True})
        for index, name in enumerate(
            (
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
        ):
            self.assertEqual(
                theme["colors"]["terminal.ansi" + name],
                self.palette["ansi"][index],
            )

    def test_optional_background_uses_the_shared_local_png_and_native_fallback(
        self,
    ):
        stylesheet = self.outputs[
            f"{vscode.EXPORT_DIR}/iris-nocturne.css"
        ].decode()
        self.assertNotIn("{{", stylesheet)
        image = (
            PROJECT_ROOT / "assets/backgrounds/iris-nocturne-dark.png"
        ).read_bytes()
        self.assertEqual(
            self.outputs[f"{vscode.EXPORT_DIR}/iris-nocturne-dark.png"], image
        )
        digest = hashlib.sha256(image).hexdigest()
        self.assertIn(f'url("./iris-nocturne-dark.png?v={digest}")', stylesheet)
        self.assertNotIn("data:image/", stylesheet)
        self.assertNotIn("https://", stylesheet)
        self.assertIn(".editor-group-container:not(.active)::after", stylesheet)
        settings = json.loads(
            self.outputs[f"{vscode.EXPORT_DIR}/settings.example.json"]
        )
        self.assertEqual(settings["workbench.colorTheme"], "Iris Nocturne")
        self.assertEqual(
            set(settings),
            {
                "workbench.colorTheme",
                "window.titleBarStyle",
                "workbench.colorCustomizations",
            },
        )
        self.assertEqual(
            set(settings["workbench.colorCustomizations"]),
            {
                "[Iris Nocturne]",
            },
        )
        appearance = json.loads(
            (EXTENSION_DIR / "managed-appearance.json").read_text(
                encoding="utf-8"
            )
        )
        self.assertNotIn("workbench.colorTheme", appearance)
        self.assertEqual(
            settings,
            {"workbench.colorTheme": "Iris Nocturne", **appearance},
        )
        self.assertEqual(
            set(appearance),
            {
                "window.titleBarStyle",
                "workbench.colorCustomizations",
            },
        )
        self.assertEqual(
            set(appearance["workbench.colorCustomizations"]["[Iris Nocturne]"]),
            {
                "terminal.background",
                "minimap.background",
                "terminalStickyScroll.background",
                "terminalStickyScrollHover.background",
                "editorGutter.background",
                "notebook.cellEditorBackground",
                "notebook.outputContainerBackgroundColor",
            },
        )
        self.assertEqual(
            set(
                appearance["workbench.colorCustomizations"][
                    "[Iris Nocturne]"
                ].values()
            ),
            {"#00000000"},
        )

    def test_native_violet_workbench_surfaces(self):
        theme = json.loads(
            self.outputs[f"{vscode.EXPORT_DIR}/iris-nocturne-color-theme.json"]
        )["colors"]
        for color, names in {
            "#211A43": ("titleBar.activeBackground", "activityBar.background"),
            "#271F50": (
                "sideBar.background",
                "sideBarTitle.background",
                "panel.background",
                "tab.inactiveBackground",
                "editorGroupHeader.tabsBackground",
            ),
            "#2C255B": (
                "editor.background",
                "breadcrumb.background",
                "terminal.background",
            ),
            "#352B65": (
                "sideBarSectionHeader.background",
                "statusBar.background",
            ),
            "#30265C": ("commandCenter.background",),
            "#665892": ("commandCenter.border", "input.border"),
            "#C6A9FF": (
                "focusBorder",
                "editorCursor.foreground",
                "editorLineNumber.activeForeground",
            ),
            "#C1B8DA": ("tab.inactiveForeground", "terminalCursor.foreground"),
        }.items():
            for name in names:
                with self.subTest(name=name):
                    self.assertEqual(theme[name], color)

    def test_workbench_retains_shared_palette_roles(self):
        colors = {
            role: f"#{index:06X}"
            for index, role in enumerate(self.palette["colors"], start=1)
        }
        theme = vscode.theme.workbench_colors(colors, self.palette["ansi"])
        for key, role in {
            "editorWhitespace.foreground": "border",
            "editorRuler.foreground": "terminal_surface",
            "editorSuggestWidget.highlightForeground": "constant",
            "list.highlightForeground": "terminal_match_text",
            "list.focusHighlightForeground": "terminal_match_text",
            "sideBar.foreground": "foreground",
            "sideBarTitle.foreground": "foreground",
            "gitDecoration.ignoredResourceForeground": "subtle",
            "statusBar.foreground": "foreground",
            "textLink.foreground": "member",
            "textLink.activeForeground": "member",
            "debugIcon.startForeground": "added",
        }.items():
            self.assertEqual(theme[key], colors[role], key)

    def test_fixed_popups_are_independent_of_terminal_colors(self):
        colors = self.palette["colors"] | {
            "terminal_float": "#112233",
            "terminal_float_selection": "#223344",
            "editor_completion_selection": "#334455",
            "terminal_border": "#445566",
        }
        theme = vscode.theme.workbench_colors(colors, self.palette["ansi"])
        self.assertEqual(theme["editorWidget.background"], "#352B65")
        self.assertEqual(theme["quickInputList.focusBackground"], "#514183")
        self.assertEqual(
            theme["editorSuggestWidget.selectedBackground"], "#514183"
        )
        self.assertEqual(theme["peekView.border"], "#7969AC")
        self.assertEqual(theme["multiDiffEditor.border"], "#554983")

    def test_workbench_uses_one_tint_per_interaction_state(self):
        theme = json.loads(
            self.outputs[f"{vscode.EXPORT_DIR}/iris-nocturne-color-theme.json"]
        )["colors"]
        for tint, names in {
            "#C6A9FF1C": (
                "list.hoverBackground",
                "toolbar.hoverBackground",
                "modernActivityBarItem.hoverBackground",
                "tab.hoverBackground",
                "modernEditorTab.hoverBackground",
                "modernTab.hoverBackground",
                "inputOption.hoverBackground",
                "settings.rowHoverBackground",
                "statusBarItem.hoverBackground",
                "statusBarItem.prominentHoverBackground",
                "notebook.cellHoverBackground",
                "notebook.cellStatusBarItemHoverBackground",
                "editorStickyScrollHover.background",
                "terminalStickyScrollHover.background",
                "editor.hoverHighlightBackground",
                "terminal.hoverHighlightBackground",
            ),
            "#403374": (
                "tab.activeBackground",
                "tab.selectedBackground",
                "modernTab.activeBackground",
                "modernEditorTab.activeBackground",
                "modernEditorTab.activeHoverBackground",
            ),
            "#3A3068": (
                "list.inactiveSelectionBackground",
                "tab.unfocusedActiveBackground",
                "modernActivityBarItem.activeBackground",
                "activityBar.activeBackground",
            ),
            "#514183": (
                "list.activeSelectionBackground",
                "settings.focusedRowBackground",
                "menu.selectionBackground",
                "quickInputList.focusBackground",
                "editorActionList.focusBackground",
                "peekViewResult.selectionBackground",
                "editorSuggestWidget.selectedBackground",
            ),
            "#C6A9FF38": (
                "notebook.selectedCellBackground",
                "selection.background",
                "terminal.selectionBackground",
            ),
            "#C6A9FF18": (
                "editor.inactiveSelectionBackground",
                "terminal.inactiveSelectionBackground",
            ),
            "#C6A9FF24": (
                "list.focusBackground",
                "notebook.focusedCellBackground",
            ),
        }.items():
            for name in names:
                with self.subTest(state=name):
                    self.assertEqual(theme[name], tint)

        # These controls replace the base fill when hovered.
        self.assertEqual(theme["button.hoverBackground"], "#5E4C91")
        self.assertEqual(theme["button.secondaryHoverBackground"], "#4F4083")
        self.assertEqual(theme["welcomePage.tileHoverBackground"], "#4F4083")
        for slider in ("scrollbarSlider", "minimapSlider"):
            self.assertEqual(theme[slider + ".hoverBackground"], "#C3B3E657")
        self.assertEqual(
            theme["inputValidation.warningBackground"],
            self.palette["colors"]["search"],
        )
        self.assertEqual(
            theme["button.background"], theme["menu.selectionBackground"]
        )

    def test_find_and_peek_distinguish_matches_without_outlines(self):
        theme = json.loads(
            self.outputs[f"{vscode.EXPORT_DIR}/iris-nocturne-color-theme.json"]
        )["colors"]
        for name in (
            "editor.findMatchBorder",
            "editor.findMatchHighlightBorder",
            "editor.findRangeHighlightBorder",
            "peekViewEditor.matchHighlightBorder",
            "searchEditor.findMatchBorder",
        ):
            self.assertEqual(theme[name], "#00000000", name)
        self.assertEqual(theme["editor.findMatchBackground"], "#FFD18A")
        self.assertEqual(theme["editor.findMatchForeground"], "#2C255B")
        self.assertEqual(
            theme["editor.findMatchHighlightForeground"], "#FBF8FF"
        )
        self.assertEqual(
            theme["editor.findMatchHighlightBackground"], "#6B579C"
        )
        self.assertEqual(
            theme["searchEditor.findMatchBackground"],
            theme["editor.findMatchHighlightBackground"],
        )
        self.assertEqual(theme["editor.linkedEditingBackground"], "#C9A1FE33")
        self.assertEqual(
            theme["editor.findRangeHighlightBackground"], "#C9A1FE13"
        )
        self.assertEqual(
            theme["peekViewEditor.matchHighlightBackground"], "#302357D9"
        )
        self.assertEqual(
            theme["peekViewResult.matchHighlightBackground"], "#C9A1FE50"
        )
        self.assertEqual(
            theme["editorOverviewRuler.findMatchForeground"], "#C9A1FEA6"
        )
        self.assertEqual(
            theme["minimap.findMatchHighlight"],
            theme["editorOverviewRuler.findMatchForeground"],
        )

    def test_gradient_uses_find_text_colors_for_results_and_overlaps(self):
        css = self.outputs[f"{vscode.EXPORT_DIR}/iris-nocturne.css"].decode()
        for selector in (
            ".findInFileMatch",
            ".search-editor-find-match-inline",
        ):
            self.assertRegex(
                css,
                re.escape(selector) + r"[^{]*\{\s*color:\s*"
                r"var\(--vscode-editor-findMatchHighlightForeground\);",
            )
        self.assertRegex(
            css,
            r"\.currentFindMatchInline\s*\{\s*"
            r"color: var\(--vscode-editor-findMatchForeground\) !important;",
        )

    def test_editor_emphasis_preserves_passive_matches_and_diff_lines(self):
        theme = json.loads(
            self.outputs[f"{vscode.EXPORT_DIR}/iris-nocturne-color-theme.json"]
        )["colors"]
        for name, expected in {
            "editor.selectionBackground": "#9877FF66",
            "editor.selectionHighlightBackground": "#404E7C66",
            "editor.wordHighlightTextBackground": "#404E7C66",
            "editor.wordHighlightBackground": "#3F5895CC",
            "editor.wordHighlightStrongBackground": "#1E7170CC",
            "editorBracketMatch.background": "#B3A9FF52",
            "editorBracketMatch.border": "#B3A9FFCC",
            "editorBracketMatch.foreground": "#FBF8FF",
            "editorSuggestWidget.focusHighlightForeground": "#E1D6FF",
            "diffEditor.insertedTextBackground": "#00C48347",
            "diffEditor.removedTextBackground": "#FF557557",
            "diffEditor.insertedLineBackground": "#263D4099",
            "diffEditor.removedLineBackground": "#44314599",
        }.items():
            self.assertEqual(theme[name], expected, name)

    def test_editor_and_workbench_affordances_share_colors(self):
        theme = json.loads(
            self.outputs[f"{vscode.EXPORT_DIR}/iris-nocturne-color-theme.json"]
        )["colors"]
        for reference, related in {
            "input.placeholderForeground": ("editor.placeholder.foreground",),
            "tree.indentGuidesStroke": ("editorIndentGuide.background1",),
            "focusBorder": (
                "inputOption.activeBorder",
                "radio.activeBorder",
                "list.dropBetweenBackground",
            ),
            "foreground": (
                "inputOption.activeForeground",
                "radio.activeForeground",
                "keybindingLabel.foreground",
                "statusBarItem.offlineForeground",
                "statusBarItem.errorForeground",
                "statusBarItem.warningForeground",
            ),
            "input.border": ("keybindingLabel.border",),
            "widget.border": ("keybindingLabel.bottomBorder",),
            "inputValidation.errorBackground": (
                "statusBarItem.errorBackground",
                "statusBarItem.offlineBackground",
            ),
            "inputValidation.warningBackground": (
                "statusBarItem.warningBackground",
            ),
            "editorError.foreground": ("list.errorForeground",),
            "list.dropBackground": (
                "editorGroup.dropBackground",
                "sideBar.dropBackground",
                "panelSection.dropBackground",
                "terminal.dropBackground",
            ),
        }.items():
            for name in related:
                with self.subTest(name=name):
                    self.assertEqual(theme[name], theme[reference])
        self.assertEqual(theme["editorInlayHint.foreground"], "#BBC0DA")
        self.assertEqual(theme["diffEditor.moveActive.border"], "#C9A1FEB3")
        self.assertEqual(theme["editor.inlineValuesBackground"], "#9DA9FF24")
        self.assertEqual(
            theme["editor.stackFrameHighlightBackground"], "#7EDBD030"
        )
        self.assertEqual(
            theme["editorIndentGuide.activeBackground1"],
            theme["focusBorder"] + "99",
        )
        self.assertEqual(
            theme["keybindingLabel.background"], theme["focusBorder"] + "1C"
        )
        self.assertEqual(
            theme["list.dropBackground"], theme["focusBorder"] + "40"
        )
        self.assertEqual(
            theme["minimap.errorHighlight"],
            theme["editorError.foreground"] + "B3",
        )
        for kind in ("added", "modified", "deleted"):
            with self.subTest(kind=kind):
                self.assertEqual(
                    theme[f"editorGutter.{kind}SecondaryBackground"],
                    theme[f"editorGutter.{kind}Background"] + "80",
                )

    def test_scm_graph_lanes_and_base_reference_use_distinct_label_fills(self):
        theme = json.loads(
            self.outputs[f"{vscode.EXPORT_DIR}/iris-nocturne-color-theme.json"]
        )["colors"]
        lanes = [theme[f"scmGraph.foreground{i}"] for i in (1, 2, 3)]
        self.assertEqual(lanes, ["#8ABFFF", "#C9A1FE", "#7EDBD0"])
        self.assertEqual(theme["scmGraph.historyItemBaseRefColor"], "#9DA9FF")

    def test_secondary_sidebar_chat_only_overrides_the_input_fill(self):
        css = self.outputs[f"{vscode.EXPORT_DIR}/iris-nocturne.css"].decode()
        theme = json.loads(
            self.outputs[f"{vscode.EXPORT_DIR}/iris-nocturne-color-theme.json"]
        )["colors"]
        self.assertRegex(
            css,
            r"\.part\.auxiliarybar \.chat-viewpane "
            r"\.interactive-session \.chat-input-container\s*\{"
            rf"\s*--vscode-input-background:\s*{theme['input.background']};\s*\}}",
        )
        self.assertEqual(theme["editor.placeholder.foreground"], "#929FC1")
        self.assertEqual(theme["input.placeholderForeground"], "#929FC1")

    def test_workbench_colors_match_between_native_theme_and_background(self):
        theme = json.loads(
            self.outputs[f"{vscode.EXPORT_DIR}/iris-nocturne-color-theme.json"]
        )["colors"]
        css = self.outputs[f"{vscode.EXPORT_DIR}/iris-nocturne.css"].decode()
        self.assertIn(
            "--vscode-titleBar-activeForeground: "
            + theme["pickerGroup.foreground"]
            + ";",
            css,
        )
        self.assertRegex(
            css,
            r"\.extension-editor > \.header > \.details "
            r"> \.title > \.preview\s*\{"
            r"\s*background-color:\s*#6A6196;",
        )
        # Gradient CSS inherits native control colors, including user overrides.
        root = css.split("\n}", 1)[0]
        for key in (
            "editorWidget.background",
            "editorWidget.border",
            "editorSuggestWidget.background",
            "editorHoverWidget.border",
            "scrollbarSlider.background",
            "quickInput.background",
            "menu.background",
            "notifications.background",
            "input.background",
            "focusBorder",
        ):
            self.assertNotIn("--vscode-" + key.replace(".", "-") + ":", root)
        for color, names in {
            "#352B65": (
                "editorWidget.background",
                "editorActionList.background",
                "peekViewEditor.background",
                "peekViewTitle.background",
                "peekViewResult.background",
                "editorSuggestWidget.background",
                "editorHoverWidget.background",
                "editorHoverWidget.statusBarBackground",
                "quickInput.background",
                "quickInputTitle.background",
                "menu.background",
                "dropdown.listBackground",
                "notifications.background",
                "notificationCenterHeader.background",
                "editorMarkerNavigation.background",
                "listFilterWidget.background",
                "debugToolBar.background",
                "debugExceptionWidget.background",
                "breadcrumbPicker.background",
                "inlineChat.background",
                "inlineChatInput.background",
                "agentFeedbackEditorWidget.background",
            ),
            "#403374": (
                "welcomePage.tileBackground",
                "terminalStickyScroll.background",
                "button.secondaryBackground",
                "statusBarItem.prominentBackground",
            ),
            "#463B72": ("textCodeBlock.background", "textPreformat.background"),
            "#271F50": (
                "input.background",
                "dropdown.background",
                "settings.textInputBackground",
                "settings.dropdownBackground",
            ),
            "#665892": (
                "input.border",
                "dropdown.border",
                "settings.textInputBorder",
                "settings.dropdownBorder",
            ),
            "#7969AC": (
                "editorWidget.border",
                "menu.border",
                "editorHoverWidget.border",
                "editorSuggestWidget.border",
                "widget.border",
                "peekView.border",
                "notifications.border",
                "notificationCenter.border",
                "notificationToast.border",
                "pickerGroup.border",
                "debugToolBar.border",
                "debugExceptionWidget.border",
                "simpleFindWidget.sashBorder",
                "inlineChat.border",
                "agentFeedbackEditorWidget.border",
            ),
            "#554983": (
                "editorGroup.border",
                "sideBar.border",
                "panel.border",
                "multiDiffEditor.border",
            ),
        }.items():
            reference, *related = names
            self.assertEqual(theme[reference], color, reference)
            for name in related:
                with self.subTest(reference=reference, name=name):
                    self.assertEqual(theme[name], theme[reference])
        for name, color in {
            "focusBorder": "#C6A9FF",
            "menu.separatorBackground": "#B4B6E23B",
            "editor.background": "#2C255B",
            "titleBar.activeBackground": "#211A43",
            "editorGroupHeader.noTabsBackground": "#271F50",
            "editor.lineHighlightBackground": "#3C3772",
        }.items():
            with self.subTest(surface=name):
                self.assertEqual(theme[name], color)
        for name in (
            "editorStickyScroll.background",
            "editorStickyScrollGutter.background",
        ):
            with self.subTest(surface=name):
                self.assertEqual(theme[name], theme["editor.background"])
        self.assertEqual(
            theme["editorStickyScroll.border"],
            self.palette["colors"]["keyword"],
        )
        self.assertEqual(theme["editorStickyScroll.shadow"], "#00000000")

    def test_gradient_editor_emphasis_is_local_to_the_stylesheet(self):
        css = self.outputs[f"{vscode.EXPORT_DIR}/iris-nocturne.css"].decode()
        self.assertIn("--vscode-editorRuler-foreground: #B1B6D02E;", css)
        self.assertNotIn(".view-ruler", css)
        self.assertRegex(
            css,
            r"\.view-overlays \.current-line,\s*"
            r"[^{}]*\.margin-view-overlays \.current-line-margin\s*\{"
            r"\s*background-color: #9DA9FF1C !important;",
        )
        for kind, fill, edge in (
            ("wordHighlight", "#3F589566", "#8ABFFF99"),
            ("wordHighlightStrong", "#1E717066", "#7EDBD099"),
        ):
            with self.subTest(kind=kind):
                self.assertRegex(
                    css,
                    rf"\.monaco-editor \.{kind}\s*\{{"
                    rf"\s*background-color: {fill};"
                    rf"\s*box-shadow: inset 0 -1px {edge};",
                )
        self.assertNotIn(".wordHighlightText", css)
        self.assertIn("--vscode-editorStickyScroll-border: #C9A1FE52;", css)

    def test_gradient_preserves_translucent_layers_over_the_shared_theme(self):
        css = self.outputs[f"{vscode.EXPORT_DIR}/iris-nocturne.css"].decode()
        for variable, color in {
            "tab-activeBackground": "#9DA9FF30",
            "tab-unfocusedActiveBackground": "#9DA9FF18",
            "notebook-selectedCellBackground": "#9DA9FF30",
            "commandCenter-background": "#B0A6DC16",
        }.items():
            self.assertIn(f"--vscode-{variable}: {color} !important;", css)
        self.assertIn("--iris-tab: #9DA9FF30;", css)
        self.assertIn("--iris-tab: #9DA9FF18;", css)
        self.assertIn("--iris-row-state: #9DA9FF30;", css)
        self.assertIn(
            "--iris-sidebar: linear-gradient(180deg, #2e2957, #103355);", css
        )
        self.assertIn(
            "--iris-panel: linear-gradient(180deg, #302b57, #123557);", css
        )

    def test_multiple_tabs_share_the_header_gradient(self):
        css = self.outputs[f"{vscode.EXPORT_DIR}/iris-nocturne.css"].decode()
        self.assertRegex(
            css,
            r"\.title\.tabs > \.tabs-and-actions-container\s*\{"
            r"\s*background: var\(--iris-chrome-gradient\) !important;",
        )
        self.assertIn("--vscode-tab-inactiveBackground: transparent;", css)
        self.assertIn("--iris-tab: var(--vscode-tab-inactiveBackground);", css)
        self.assertRegex(
            css,
            r"\.sticky-tabs-background\s*\{"
            r"\s*background: var\(--iris-chrome-gradient\), "
            r"var\(--iris-editor-backing\) !important;",
        )

    def test_gradient_list_selection_survives_hover_and_blur(self):
        css = self.outputs[f"{vscode.EXPORT_DIR}/iris-nocturne.css"].decode()
        for selector, prop, tint in (
            (
                ".monaco-list-row:hover:not(.force-no-hover, .selected)",
                "background-color",
                "#C6A9FF1C",
            ),
            (".monaco-list-row.selected", "background-color", "#9DA9FF20"),
            (
                "&:focus-within .monaco-list-row.selected",
                "background-color",
                "#9DA9FF30",
            ),
            (
                "&:hover:not(.force-no-hover, .selected)",
                "--iris-row-state",
                "#A8A2EC10",
            ),
            ("&.selected", "--iris-row-state", "#9DA9FF20"),
        ):
            with self.subTest(selector=selector):
                self.assertRegex(
                    css,
                    re.escape(selector) + rf"\s*\{{\s*{prop}: {tint}\b",
                )

    def test_sticky_backings_follow_their_host_surface(self):
        css = self.outputs[f"{vscode.EXPORT_DIR}/iris-nocturne.css"].decode()
        theme = json.loads(
            self.outputs[f"{vscode.EXPORT_DIR}/iris-nocturne-color-theme.json"]
        )["colors"]
        self.assertIn(
            "--iris-window-image: var(--iris-background) "
            "0 0 / 100% 100vh fixed no-repeat;",
            css,
        )
        pinned = theme["editorStickyScroll.background"]
        self.assertIn(
            f"--iris-editor-backing: var(--iris-window-image) {pinned};", css
        )
        self.assertRegex(
            css,
            r"\.part\.editor\.modal-editor-part\s*\{"
            rf"\s*--iris-editor-backing: {pinned};",
        )
        self.assertNotIn("position-anchor:", css)
        self.assertNotIn("anchor-scope:", css)
        self.assertNotIn("background-image: inherit", css)
        self.assertNotIn(":hover) > .context-view", css)
        self.assertNotIn("var(--iris-region-background)", css)
        self.assertRegex(
            css,
            r"&\.peek\s*\{\s*--iris-pinned: #352B65;"
            r"\s*--vscode-editorStickyScrollHover-background: #453976;",
        )
        self.assertRegex(
            css,
            r"\.browser-overlay-paused-message\s*\)\s*\{\s*background: "
            + theme["editorWidget.background"]
            + r" !important;",
        )
        self.assertRegex(
            css,
            r"\.notebook-sticky-scroll-container\s*\{"
            r"\s*background: var\(--iris-editor-backing\) !important;"
            r"\s*box-shadow: inset 0 -1px #A7A1CF3B;",
        )
        for region in ("sidebar", "panel"):
            self.assertIn(
                f"--iris-pane: var(--iris-{region}) "
                "0 0 / 100% 100vh fixed no-repeat;",
                css,
            )
        self.assertIn("background: var(--iris-pane-backing) !important;", css)
        self.assertIn(
            "--iris-pinned: var(--iris-pane-backing, "
            "var(--iris-editor-backing));",
            css,
        )
        self.assertIn(
            ".part.editor:not(.modal-editor-part) .monaco-editor "
            ".sticky-widget:not(.peek)",
            css,
        )
        self.assertRegex(
            css,
            r"\.terminal-sticky-scroll\s*\{\s*background: "
            r"linear-gradient\(#9DA9FF10, #9DA9FF10\),\s*"
            r"var\(--iris-pane-backing, var\(--iris-window-image\) "
            + theme["terminalStickyScroll.background"],
        )
        self.assertRegex(
            css,
            r"\.multiDiffEntry > \.header\s*\{"
            r"\s*background: #9DA9FF1C !important;\s*&\.shadow\s*\{"
            r"\s*background: #2C255B\s*"
            r"linear-gradient\(#9DA9FF1C, #9DA9FF1C\) !important;",
        )

    def test_tree_surfaces_have_solid_fallbacks(self):
        theme = json.loads(
            self.outputs[f"{vscode.EXPORT_DIR}/iris-nocturne-color-theme.json"]
        )["colors"]
        for region in ("sideBar", "panel"):
            with self.subTest(region=region):
                self.assertEqual(
                    theme[f"{region}StickyScroll.background"],
                    "#271F50",
                )
                self.assertEqual(
                    theme[f"{region}SectionHeader.background"],
                    "#352B65",
                )
                self.assertEqual(
                    theme[f"{region}StickyScroll.border"], "#A7A1CF3B"
                )
                self.assertEqual(
                    theme[f"{region}StickyScroll.shadow"], "#00000000"
                )
        for name, color in {
            "tree.indentGuidesStroke": "#B1B6D040",
            "tree.inactiveIndentGuidesStroke": "#B1B6D01F",
        }.items():
            with self.subTest(color=name):
                self.assertEqual(theme[name], color)
        self.assertEqual(
            theme["multiDiffEditor.headerBackground"],
            theme["sideBarTitle.background"],
        )


if __name__ == "__main__":
    unittest.main()
