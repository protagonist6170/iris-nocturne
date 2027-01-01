"""Check the build command, cross-application exports and VSIX packaging."""

import json
from pathlib import Path
import plistlib
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from unittest import mock

from generator import PROJECT_ROOT
from generator import source
from generator.ports import generate_ports
from renderers.vscode.theme import D_CHROME


class BuildTest(unittest.TestCase):
    def test_build_from_another_directory_packages_only_vscode(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            command = [
                sys.executable,
                "-B",
                str(PROJECT_ROOT / "build.py"),
                "--output-root",
                "dist",
            ]
            subprocess.run(command, cwd=root, check=True, capture_output=True)
            subprocess.run(
                command + ["--check"], cwd=root, check=True, capture_output=True
            )
            output = root / "dist"
            self.assertEqual(list(output.iterdir()), [output / "vscode"])
            self.assertEqual(
                {p.name for p in (output / "vscode").iterdir()},
                {
                    "iris-nocturne.vsix",
                    "iris-nocturne-color-theme.json",
                    "iris-nocturne.css",
                    "iris-nocturne-dark.png",
                    "settings.example.json",
                },
            )
            theme = output / "vscode/iris-nocturne-color-theme.json"
            self.assertEqual(
                theme.read_bytes(),
                generate_ports()[
                    "vscode/themes/iris-nocturne-color-theme.json"
                ],
            )
            theme.write_bytes(b"changed")
            result = subprocess.run(
                command + ["--check"],
                cwd=root,
                capture_output=True,
                check=False,
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn(theme.name.encode(), result.stderr)
            self.assertEqual(theme.read_bytes(), b"changed")

    def test_terminal_ui_roles_affect_only_consuming_exports(self):
        with tempfile.TemporaryDirectory() as directory:
            theme_dir = shutil.copytree(
                source.THEME_DIR, Path(directory) / "theme"
            )
            with mock.patch.object(source, "THEME_DIR", theme_dir):
                original = generate_ports()
                palette_path = theme_dir / "palette.json"
                palette = json.loads(palette_path.read_text(encoding="utf-8"))
                for role in palette["colors"]:
                    if role.startswith("terminal_"):
                        palette["colors"][role] = "#123456"
                palette_path.write_text(json.dumps(palette), encoding="utf-8")
                updated = generate_ports()
        for name in (
            "bat/iris-nocturne.tmTheme",
            "ghostty/iris-nocturne-gradient.ghostty",
            "fzf/iris-nocturne.sh",
            "neovim/lua/iris_nocturne/palette.lua",
            "lazygit/iris-nocturne.yml",
            "yazi/iris-nocturne.yazi/flavor.toml",
        ):
            with self.subTest(name=name):
                self.assertNotEqual(original[name], updated[name])
        for name in (
            "ghostty/themes/iris-nocturne",
            "zsh/iris-nocturne.zsh",
            "starship/iris-nocturne.toml",
        ):
            with self.subTest(name=name):
                self.assertEqual(original[name], updated[name])
        name = "vscode/themes/iris-nocturne-color-theme.json"
        expected = json.loads(original[name])
        # Only the shared Neovim UI roles can affect the VS Code export.
        for key in (
            "editorRuler.foreground",
            "list.highlightForeground",
            "list.focusHighlightForeground",
            "editorSuggestWidget.focusHighlightForeground",
        ):
            expected["colors"][key] = "#123456"
        self.assertEqual(expected, json.loads(updated[name]))

    def test_terminal_fills_follow_workbench_layers(self):
        outputs = generate_ports()
        workbench = json.loads(
            outputs["vscode/themes/iris-nocturne-color-theme.json"]
        )
        vs = workbench["colors"]

        def over(color, base):
            *tint, alpha = bytes.fromhex(color[1:])
            rgb = bytes.fromhex(base[1:])
            return (
                "#"
                + bytes(
                    round((a * alpha + b * (255 - alpha)) / 255)
                    for a, b in zip(tint, rgb, strict=True)
                )
                .hex()
                .upper()
            )

        canvas = vs["editor.background"]
        palette = source.load_dark_theme()[0]["colors"]
        selected = palette["terminal_raised"]
        ghostty = dict(
            line.split(" = ", 1)
            for line in outputs["ghostty/themes/iris-nocturne"]
            .decode()
            .splitlines()
            if " = " in line and not line.startswith("palette = ")
        )
        self.assertEqual(
            ghostty,
            {
                "background": canvas,
                "foreground": vs["terminal.foreground"],
                "cursor-color": vs["editorCursor.foreground"],
                "cursor-text": canvas,
                "selection-background": over(
                    vs["terminal.selectionBackground"], canvas
                ),
                "selection-foreground": vs["terminal.foreground"],
                "search-background": vs["editor.findMatchHighlightBackground"],
                "search-foreground": vs["editor.findMatchHighlightForeground"],
                "search-selected-background": vs["editor.findMatchBackground"],
                "search-selected-foreground": vs["editor.findMatchForeground"],
                "split-divider-color": vs["editorGroup.border"],
                "unfocused-split-fill": vs["titleBar.activeBackground"],
            },
        )
        self.assertEqual(palette["editor_selection"], "#3F499D")
        self.assertEqual(
            palette["editor_reference_text"],
            over(vs["editor.wordHighlightTextBackground"], canvas),
        )
        # Neovim needs opaque equivalents of the gradient stylesheet's tints.
        midpoint = "#1C2C55"
        for role, tint in {
            "terminal_current_line": "LINE_TINT",
            "terminal_reference": "READ_TINT",
            "terminal_reference_write": "WRITE_TINT",
        }.items():
            self.assertEqual(
                palette[role], over(D_CHROME[tint], midpoint), role
            )
        for role, key in {
            "terminal_reference": "editorInfo.foreground",
            "terminal_reference_write": "editorHint.foreground",
        }.items():
            self.assertEqual(
                palette[role + "_underline"],
                over(vs[key] + "99", palette[role]),
                role,
            )
        self.assertEqual(
            palette["editor_find_current"], vs["editor.findMatchBackground"]
        )
        self.assertEqual(
            palette["editor_find_match"],
            vs["editor.findMatchHighlightBackground"],
        )
        self.assertEqual(
            vs["quickInputList.focusBackground"],
            vs["editorSuggestWidget.selectedBackground"],
        )
        xml = plistlib.loads(outputs["bat/iris-nocturne.tmTheme"])
        defaults = xml["settings"][0]["settings"]
        self.assertEqual(
            defaults["lineHighlight"], vs["editor.lineHighlightBackground"]
        )
        self.assertEqual(
            defaults["findHighlight"], palette["terminal_find_current"]
        )
        self.assertEqual(defaults["selection"], selected)
        shared = xml["settings"][1:]
        self.assertEqual(shared, workbench["tokenColors"][: len(shared)])

        claude = json.loads(outputs["claude-code/iris-nocturne.json"])[
            "overrides"
        ]
        delta = outputs["delta/iris-nocturne.gitconfig"].decode()
        self.assertIn(
            f'grep-match-word-style = "{palette["terminal_find_match_text"]} '
            f'{palette["terminal_find_match"]}"',
            delta,
        )
        for token, change, word in (
            ("diffAdded", "inserted", "#2F4648"),
            ("diffRemoved", "removed", "#4E364F"),
        ):
            line = over(vs[f"diffEditor.{change}LineBackground"], canvas)
            self.assertEqual(claude[token], line)
            self.assertEqual(claude[token + "Word"], word)

    def test_claude_messages_preserve_selection_and_diff_colors(self):
        claude = json.loads(generate_ports()["claude-code/iris-nocturne.json"])[
            "overrides"
        ]
        for token in (
            "userMessageBackground",
            "bashMessageBackgroundColor",
            "memoryBackgroundColor",
            "composerSidebarBackground",
        ):
            self.assertEqual(claude[token], "#2E3261", token)
        self.assertEqual(claude["userMessageBackgroundHover"], "#3B3C70")
        self.assertEqual(claude["selectionBg"], "#49487B")
        self.assertEqual(claude["promptBorder"], "#6E6A92")
        for token in (
            "diffAddedDimmed",
            "diffRemovedDimmed",
            "rate_limit_empty",
        ):
            self.assertEqual(claude[token], "#36325D", token)

    def test_exports_share_syntax_and_have_valid_formats(self):
        outputs = generate_ports()
        xml = outputs["bat/iris-nocturne.tmTheme"]
        self.assertEqual(outputs["codex/iris-nocturne.tmTheme"], xml)
        self.assertEqual(
            outputs["yazi/iris-nocturne.yazi/tmtheme.xml"],
            xml,
        )
        for name, data in outputs.items():
            if name.endswith(".toml"):
                with self.subTest(name=name):
                    tomllib.loads(data.decode("utf-8"))

    def test_popup_borders_do_not_change_terminal_dividers(self):
        palette, rules = source.load_dark_theme()
        palette["colors"]["terminal_float_border"] = "#123456"
        with mock.patch.object(
            source, "load_dark_theme", return_value=(palette, rules)
        ):
            updated = generate_ports()
        original = generate_ports()
        self.assertEqual(
            {path for path in updated if original[path] != updated[path]},
            {
                "fzf/iris-nocturne.sh",
                "neovim/lua/iris_nocturne/palette.lua",
                "yazi/iris-nocturne.yazi/flavor.toml",
            },
        )
        yazi = tomllib.loads(
            updated["yazi/iris-nocturne.yazi/flavor.toml"].decode()
        )
        self.assertEqual(yazi["mgr"]["border_style"]["fg"], "#6E6A92")
        self.assertEqual(yazi["input"]["border"]["fg"], "#9DA9FF")
        for menu in (
            "which",
            "confirm",
            "spot",
            "pick",
            "cmp",
            "tasks",
            "help",
        ):
            self.assertEqual(yazi[menu]["border"]["fg"], "#123456", menu)

    def test_panel_and_message_roles_only_affect_their_consumers(self):
        original = generate_ports()
        palette, rules = source.load_dark_theme()
        for role in palette["colors"]:
            if role.startswith(("terminal_panel_", "terminal_message_")):
                palette["colors"][role] = "#123456"
        with mock.patch.object(
            source, "load_dark_theme", return_value=(palette, rules)
        ):
            updated = generate_ports()
        self.assertEqual(
            {path for path in original if original[path] != updated[path]},
            {
                "lazygit/iris-nocturne.yml",
                "btop/iris-nocturne.theme",
                "claude-code/iris-nocturne.json",
            },
        )

    def test_fzf_matches_and_separators(self):
        fragment = generate_ports()["fzf/iris-nocturne.sh"].decode()
        options = fragment.split("--color=dark,", 1)[1].split("'", 1)[0]
        colors = dict(pair.split(":", 1) for pair in options.split(","))
        for key, value in {
            "hl": "#9DA9FF",
            "hl+": "#D2B5FF",
            "bg+": "#2F3768",
            "border": "#5D6D9A",
            "preview-border": "#5D6D9A",
            "separator": "#6E6A92",
            "bg": "-1",
            "gutter": "-1",
            "preview-bg": "-1",
        }.items():
            self.assertEqual(colors[key], value, key)

    def test_representative_exports_use_palette_roles(self):
        outputs = generate_ports()
        starship = outputs["starship/iris-nocturne.toml"].decode("utf-8")
        starship_colors = tomllib.loads(starship)["palettes"]["iris-nocturne"]
        colors = source.load_dark_theme()[0]["colors"]
        neovim_palette = outputs["neovim/lua/iris_nocturne/palette.lua"].decode(
            "utf-8"
        )
        for role in (
            "terminal_surface",
            "terminal_raised",
            "terminal_selection",
            "terminal_border",
            "terminal_float_border",
        ):
            self.assertIn(f'["{role}"] = "{colors[role]}"', neovim_palette)
        yazi_theme = tomllib.loads(
            outputs["yazi/iris-nocturne.yazi/flavor.toml"].decode("utf-8")
        )
        self.assertEqual(
            yazi_theme["tabs"]["inactive"]["bg"], colors["terminal_inactive"]
        )
        self.assertEqual(
            yazi_theme["indicator"]["current"],
            {"bg": colors["terminal_raised"]},
        )
        self.assertEqual(colors["terminal_raised"], "#2F3768")
        for section, key in {
            "tabs": "active",
            "pick": "active",
            "cmp": "active",
            "tasks": "hovered",
            "help": "hovered",
            "confirm": "btn_yes",
            "spot": "tbl_cell",
            "input": "selected",
        }.items():
            self.assertEqual(
                yazi_theme[section][key]["bg"],
                colors["terminal_raised"],
                f"{section}.{key}",
            )
        self.assertEqual(
            yazi_theme["indicator"]["parent"],
            {"bg": colors["terminal_inactive"]},
        )
        self.assertEqual(yazi_theme["git"]["unstaged"]["fg"], colors["changed"])
        self.assertEqual(
            yazi_theme["git"]["untracked"]["fg"], colors["warning"]
        )
        status = yazi_theme["iris-nocturne-status"]
        for key, role in {
            "check_marked": "accent",
            "check_selected": "keyword",
        }.items():
            self.assertEqual(status[key], {"fg": colors[role], "bold": True})
        btop_theme = outputs["btop/iris-nocturne.theme"].decode("utf-8")
        for field, role in {
            "meter_bg": "terminal_surface",
            "selected_bg": "terminal_raised",
            "proc_follow_bg": "terminal_raised",
            "followed_bg": "terminal_raised",
            "upload_start": "function",
            "cpu_box": "terminal_panel_cpu",
            "mem_box": "terminal_panel_mem",
            "net_box": "terminal_panel_net",
            "proc_box": "terminal_panel_proc",
            "div_line": "terminal_panel_border",
            "hi_fg": "accent",
            "cpu_mid": "keyword",
            "download_start": "hint",
            "temp_mid": "warning",
        }.items():
            self.assertIn(f'theme[{field}]="{colors[role]}"', btop_theme)
        for field, role in {
            "function_reference": "function_reference",
            "function": "function",
            "lavender": "function",
            "teal": "hint",
        }.items():
            self.assertEqual(starship_colors[field], colors[role])


if __name__ == "__main__":
    unittest.main()
