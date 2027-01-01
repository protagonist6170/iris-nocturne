"""Validation of shared palettes and syntax inputs."""

from contextlib import redirect_stderr
import io
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest import mock

import build
from generator import source


class ThemeSourceTest(unittest.TestCase):
    def test_invalid_syntax_rules_are_rejected_before_rendering(self):
        token = {
            "name": "keyword",
            "scopes": ["keyword"],
            "role": "keyword",
            "style": "",
        }
        invalid = [
            None,
            {},
            [None],
            [{}],
            *[
                [{**token, key: value}]
                for key, value in (
                    ("name", None),
                    ("role", None),
                    ("style", None),
                    ("scopes", "keyword"),
                    ("scopes", [1]),
                    ("scopes", []),
                    ("scopes", ["keyword", " "]),
                    ("role", "unknown"),
                )
            ],
        ]
        for tokens in invalid:
            with self.subTest(tokens=tokens), self.assertRaises(ValueError):
                source.resolve_token_rules({"keyword": "#123456"}, tokens)

    def test_shared_swatch_and_explicit_override(self):
        with tempfile.TemporaryDirectory() as directory:
            theme = shutil.copytree(source.THEME_DIR, Path(directory) / "theme")
            path = theme / "palette.json"
            data = json.loads(path.read_text())
            data["colors"]["terminal_raised"] = "#AABBCC"
            data["colors"]["terminal_float_selection"] = "#112233"
            path.write_text(json.dumps(data))
            with mock.patch.object(source, "THEME_DIR", theme):
                palette, _ = source.load_dark_theme()
                colors = palette["colors"]
                self.assertEqual(
                    colors["editor_completion_selection"], "#AABBCC"
                )
                self.assertEqual(colors["terminal_float_selection"], "#112233")
                for bad in ("$unknown", "$editor_completion_selection"):
                    data["colors"]["terminal_raised"] = bad
                    path.write_text(json.dumps(data))
                    with self.assertRaisesRegex(ValueError, "RGB"):
                        source.load_dark_theme()

    def test_shared_loader_keeps_rgb_and_ansi_validation(self):
        palette, _ = source.load_dark_theme()
        invalid = [
            palette | {"ansi": palette["ansi"][:-1]},
            palette | {"ansi": [*palette["ansi"][:-1], "#12345678"]},
            palette | {"colors": palette["colors"] | {"keyword": "bad"}},
        ]
        with tempfile.TemporaryDirectory() as directory:
            theme_dir = Path(directory)
            shutil.copy2(source.THEME_DIR / "textmate.json", theme_dir)
            with mock.patch.object(source, "THEME_DIR", theme_dir):
                for sample in invalid:
                    with self.subTest(palette=sample):
                        (theme_dir / "palette.json").write_text(
                            json.dumps(sample), encoding="utf-8"
                        )
                        with self.assertRaisesRegex(ValueError, "RGB.*16 ANSI"):
                            source.load_dark_theme()

    def test_malformed_palettes_fail_before_either_target_writes(self):
        palette, _ = source.load_dark_theme()
        invalid = {
            "null": None,
            "missing colors": {"ansi": palette["ansi"]},
            "missing ansi": {"colors": palette["colors"]},
            "list of colors": palette | {"colors": []},
            "invalid role": palette
            | {"colors": palette["colors"] | {'bad"role': "#123456"}},
            "null ansi": palette | {"ansi": None},
            "object with 16 RGB keys": palette
            | {"ansi": dict.fromkeys(palette["ansi"])},
        }
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            theme = shutil.copytree(source.THEME_DIR, root / "theme")
            for case, data in invalid.items():
                (theme / "palette.json").write_text(json.dumps(data))
                for target in ("ports", "vscode"):
                    output = root / case / target
                    argv = [
                        "build.py",
                        "--target",
                        target,
                        "--output-root",
                        str(output),
                    ]
                    with (
                        self.subTest(case=case, target=target),
                        mock.patch.object(source, "THEME_DIR", theme),
                        mock.patch("sys.argv", argv),
                        redirect_stderr(io.StringIO()) as errors,
                    ):
                        self.assertEqual(build.main(), 1)
                        self.assertIn("palette.json", errors.getvalue())
                        self.assertFalse(output.exists())

    def test_base_icons_reject_unknown_fields_and_conflicting_colors(self):
        icon = '{ name = "R", text = "R", fg = "#123456" }'
        other = '{ name = "r", text = "R", fg = "#654321" }'
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            icons = root / "icons"
            icons.mkdir()
            (icons / "purposes.toml").write_text("")
            for data in (
                "files = [",
                "files = []\nexts = []\nextensions = []",
                f"files = []\nexts = [{icon}, {other}]",
                (
                    'files = []\nexts = [{ name = "R", text = "R", '
                    'fg = "#123456", color = "typo" }]'
                ),
            ):
                (icons / "base.toml").write_text(data)
                with (
                    self.subTest(data=data),
                    mock.patch.object(source, "THEME_DIR", root),
                    self.assertRaisesRegex(ValueError, "base.toml"),
                ):
                    source.load_file_icons({})

    def test_equivalent_base_icons_merge_before_purpose_overrides(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            icons = root / "icons"
            icons.mkdir()
            (icons / "base.toml").write_text(
                "files = []\nexts = [\n"
                '  {name="R", text="R", fg="#ABCDEF"},\n'
                '  {name="r", text="R", fg="#abcdef"},\n'
                "]\n"
            )
            purposes = icons / "purposes.toml"
            purposes.write_text("")
            colors = {"accent": "#123456"}
            with mock.patch.object(source, "THEME_DIR", root):
                self.assertEqual(len(source.load_file_icons(colors)["exts"]), 1)
                rule = '[code]\ntext="C"\nrole="accent"\nexts=["R"]\n'
                purposes.write_text(rule)
                self.assertEqual(
                    source.load_file_icons(colors)["exts"],
                    [{"name": "r", "text": "C", "fg": "#123456"}],
                )
                purposes.write_text(
                    rule + '[other]\ntext="D"\nrole="accent"\nexts=["r"]\n'
                )
                with self.assertRaisesRegex(ValueError, "purposes.toml.*exts"):
                    source.load_file_icons(colors)


if __name__ == "__main__":
    unittest.main()
