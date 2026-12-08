"""Checks for preserving managed application configuration."""

import json
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest import mock

import build
import theme_source


class BuildTest(unittest.TestCase):
    def test_dotfiles_target_checks_only_home_exports_without_writing(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            command = [
                sys.executable, "-B", str(theme_source.THEME_DIR / "build.py"),
                "--output-root", directory, "--target", "dotfiles",
            ]
            subprocess.run(command, check=True, capture_output=True)
            self.assertFalse((root / "vscode").exists())
            subprocess.run(command + ["--check"], check=True, capture_output=True)

            relative = ".config/lsd/colors.yaml"
            changed = root / relative
            changed.write_bytes(b"local: edit\n")
            missing = ".claude/themes/iris-nocturne.json"
            (root / missing).unlink()
            result = subprocess.run(command + ["--check"], capture_output=True, text=True)
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertIn(f"--- home/{relative}", result.stdout)
            self.assertIn(f"+++ generated/{relative}", result.stdout)
            self.assertIn("-local: edit", result.stdout)
            self.assertIn(f"Missing: home/{missing}", result.stdout)
            self.assertEqual(changed.read_bytes(), b"local: edit\n")
            self.assertFalse((root / missing).exists())

            (root / ".config/starship.toml").write_text("# missing markers\n")
            result = subprocess.run(command + ["--check"], capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertIn(".config/starship.toml", result.stderr)

    def test_terminal_ui_roles_affect_only_consuming_exports(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory)
            for name in ("palette.json", "textmate.json", "LICENSE"):
                shutil.copyfile(theme_source.THEME_DIR / name, source / name)
            for name in ("assets", "docs"):
                shutil.copytree(theme_source.THEME_DIR / name, source / name)

            with mock.patch.object(theme_source, "THEME_DIR", source):
                original = build.generate()
                palette_path = source / "palette.json"
                palette = json.loads(palette_path.read_text(encoding="utf-8"))
                for role in palette["colors"]:
                    if role.startswith("terminal_"):
                        palette["colors"][role] = "#123456"
                palette_path.write_text(json.dumps(palette), encoding="utf-8")
                updated = build.generate()
        for name in (
            ".config/fzf/iris-nocturne.sh",
            ".config/nvim/lua/iris_nocturne/palette.lua",
            ".config/lazygit/themes/iris-nocturne.yml",
            ".config/yazi/flavors/iris-nocturne.yazi/flavor.toml",
        ):
            with self.subTest(name=name):
                self.assertNotEqual(original[name], updated[name])
        for name in (
            "vscode/iris-nocturne-color-theme.json",
            ".config/bat/themes/iris-nocturne.tmTheme",
            ".config/starship.toml",
        ):
            with self.subTest(name=name):
                self.assertEqual(original[name], updated[name])

    def test_generation_preserves_source_configuration(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory)
            config = source / ".config/starship.toml"
            config.parent.mkdir()
            prefix = f'palette = "previous"\n{build.BEGIN}\r\n'.encode()
            suffix = (
                f"{build.END}\r\n# my prompt\n"
                '[character]\r\nsuccess_symbol = "keep"'
            ).encode()
            original = prefix + suffix
            config.write_bytes(original)
            outputs = build.generate(source)
            self.assertEqual(config.read_bytes(), original)
            starship = outputs[".config/starship.toml"]
            self.assertTrue(starship.startswith(prefix))
            self.assertTrue(starship.endswith(suffix))
            body = starship[len(prefix) : -len(suffix)]
            self.assertNotIn(b"\n", body.replace(b"\r\n", b""))
            config.write_bytes(starship)
            self.assertEqual(
                build.generate(source)[".config/starship.toml"], starship
            )

    def test_export_rejects_markers_that_move_a_following_setting(self):
        for relative, before, after in (
            (".config/starship.toml", "", 'palette = "iris-nocturne"'),
            (".config/herdr/config.toml", "[theme]\n", 'name = "catppuccin"'),
        ):
            with (
                self.subTest(relative=relative),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                config = root / "source" / relative
                config.parent.mkdir(parents=True)
                original = (
                    f"{before}{build.BEGIN}\n{build.END}\n\n# keep\n{after}\n"
                )
                config.write_text(original, encoding="utf-8")
                output = root / "output"
                command = [
                    sys.executable, "-B",
                    str(theme_source.THEME_DIR / "build.py"),
                    "--source-root", str(root / "source"),
                    "--output-root", str(output),
                ]
                for options in ([], ["--check"]):
                    result = subprocess.run(
                        command + options, capture_output=True, text=True
                    )
                    self.assertEqual(result.returncode, 1)
                    self.assertIn(relative, result.stderr)
                    self.assertIn("Move the markers", result.stderr)
                    self.assertFalse(output.exists())
                self.assertEqual(config.read_text(encoding="utf-8"), original)

    def test_keys_can_follow_a_block_if_their_table_is_preserved(self):
        for header, table in (
            ('[theme."custom"]', "custom"),
            ("# [theme.custom]", None),
        ):
            with self.subTest(header=header):
                config = (
                    f"[theme]\n{build.BEGIN}\n{header}\n{build.END}\nextra = 1\n"
                )
                result = build.replace_block(
                    config, '[theme.custom]\naccent = "blue"\n',
                    preserve_disabled=True,
                )
                theme = tomllib.loads(result)["theme"]
                self.assertEqual((theme[table] if table else theme)["extra"], 1)

    def test_exports_share_syntax_and_have_valid_formats(self):
        outputs = build.generate()
        self.assertTrue(
            {
                "vscode/iris-nocturne.vsix",
                "vscode/iris-nocturne-color-theme.json",
                "vscode/iris-nocturne.css",
                "vscode/settings.example.json",
            }.issubset(outputs),
        )
        xml = outputs[".config/bat/themes/iris-nocturne.tmTheme"]
        self.assertEqual(outputs[".codex/themes/iris-nocturne.tmTheme"], xml)
        self.assertEqual(
            outputs[".config/yazi/flavors/iris-nocturne.yazi/tmtheme.xml"],
            xml,
        )
        for name, data in outputs.items():
            if name.endswith(".toml"):
                with self.subTest(name=name):
                    tomllib.loads(data.decode("utf-8"))

    def test_representative_exports_use_palette_roles(self):
        outputs = build.generate()
        starship = outputs[".config/starship.toml"].decode("utf-8")
        starship_colors = tomllib.loads(starship)["palettes"]["iris-nocturne"]
        colors = theme_source.load_dark_theme()[0]["colors"]
        neovim_palette = outputs[
            ".config/nvim/lua/iris_nocturne/palette.lua"
        ].decode("utf-8")
        for role in (
            "terminal_surface", "terminal_raised", "terminal_selection",
            "terminal_border",
        ):
            self.assertIn(f'["{role}"] = "{colors[role]}"', neovim_palette)
        yazi_theme = tomllib.loads(
            outputs[".config/yazi/flavors/iris-nocturne.yazi/flavor.toml"].decode(
                "utf-8"
            )
        )
        self.assertEqual(
            yazi_theme["tabs"]["inactive"]["bg"], colors["terminal_surface"]
        )
        btop_theme = outputs[".config/btop/themes/iris-nocturne.theme"].decode(
            "utf-8"
        )
        for field, role in {
            "meter_bg": "terminal_surface",
            "selected_bg": "terminal_raised",
            "proc_follow_bg": "terminal_raised",
            "followed_bg": "terminal_raised",
            "upload_start": "function",
        }.items():
            self.assertIn(f'theme[{field}]="{colors[role]}"', btop_theme)
        for field, role in {
            "function_reference": "function_reference",
            "function": "function",
            "lavender": "function",
        }.items():
            self.assertEqual(starship_colors[field], colors[role])

    def test_herdr_disabled_block_preserves_comments_and_rejects_mixed_state(
        self,
    ):
        block = '[theme.custom]\ntext = "#123456"\n'
        prefix = f'title = "keep"\n{build.BEGIN}\n'
        suffix = f'{build.END}\n[other]\nvalue = "keep"\n'
        for header in (
            "# [theme.custom]",
            "# [theme.custom] # disabled temporarily",
            "  #\t[theme.custom]\t# 停用说明",
        ):
            with self.subTest(header=header):
                source = prefix + header + '\n# text = "#ffffff"\n' + suffix
                result = build.replace_block(
                    source, block, preserve_disabled=True
                )
                self.assertEqual(
                    result,
                    prefix + '# [theme.custom]\n# text = "#123456"\n' + suffix,
                )
                self.assertNotIn("theme", tomllib.loads(result))
                with self.assertRaisesRegex(ValueError, "fully commented"):
                    build.replace_block(
                        prefix + header + '\ntext = "#ffffff"\n' + suffix,
                        block,
                        preserve_disabled=True,
                    )
        active = build.replace_block(
            prefix + '[theme.custom] # enabled\ntext = "#ffffff"\n' + suffix,
            block,
            preserve_disabled=True,
        )
        self.assertEqual(
            tomllib.loads(active)["theme"]["custom"]["text"], "#123456"
        )


if __name__ == "__main__":
    unittest.main()
