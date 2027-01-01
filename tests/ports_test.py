"""A clean checkout should be usable without a private configuration tree."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import tomllib
import unittest
from unittest.mock import patch

from generator import manifest
from generator import PROJECT_ROOT
from generator import source
from generator.ports import generate_ports
from generator.ports import generate_vscode


class PortsTest(unittest.TestCase):
    def build(self, root, *args, ok=True):
        result = subprocess.run(
            [
                sys.executable,
                "-B",
                str(PROJECT_ROOT / "build.py"),
                "--target",
                "ports",
                "--output-root",
                str(root),
                *args,
            ],
            capture_output=True,
            check=False,
            text=True,
            cwd=root.parent,
        )
        self.assertEqual(result.returncode == 0, ok, result.stderr)
        return result

    def test_isolated_generation_and_read_only_check(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "ports"
            self.build(root)
            readme = root / "ghostty/README.md"
            readme.write_bytes(b"manual notes\n")
            theme = root / "ghostty/themes/iris-nocturne"
            self.assertIn(b"background = #", theme.read_bytes())
            self.assertNotIn(b"font-family", theme.read_bytes())
            self.assertNotIn(b"background-image", theme.read_bytes())
            stamp = theme.stat().st_mtime_ns
            self.build(root)
            self.assertEqual(theme.stat().st_mtime_ns, stamp)
            self.build(root, "--check")
            theme.write_bytes(b"stale")
            palette = root / "neovim/lua/iris_nocturne/palette.lua"
            palette.unlink()
            failed = self.build(root, "--check", ok=False)
            self.assertIn("ghostty/themes/iris-nocturne", failed.stderr)
            self.assertIn("palette.lua", failed.stderr)
            self.assertFalse(palette.exists())
            self.assertEqual(theme.read_bytes(), b"stale")
            self.build(root)
            self.assertEqual(readme.read_bytes(), b"manual notes\n")
            stale = root / "ghostty/themes/old-name"
            stale.write_bytes(b"obsolete")
            self.assertIn(
                "old-name", self.build(root, "--check", ok=False).stderr
            )
            self.assertTrue(stale.exists())

    def test_never_import_personal_settings_or_follow_output_links(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "ports"
            self.build(root, "--source-root", directory, ok=False)
            outside = Path(directory) / "personal"
            outside.mkdir()
            linked = Path(directory) / "linked"
            linked.symlink_to(outside, target_is_directory=True)
            self.build(linked, ok=False)
            root.mkdir()
            (root / "starship").symlink_to(outside, target_is_directory=True)
            self.build(root, ok=False)
            self.assertEqual(list(outside.iterdir()), [])
            self.assertFalse((root / "ghostty").exists())

    def test_public_starship_snippet_only_contains_the_palette(self):
        data = tomllib.loads(
            generate_ports()["starship/iris-nocturne.toml"].decode()
        )
        self.assertEqual(list(data), ["palettes"])
        self.assertEqual(list(data["palettes"]), ["iris-nocturne"])

    def test_ansi_and_rgb_file_rules_share_all_classifications(self):
        ports = generate_ports()

        def rules(name):
            text = ports["ls-colors/" + name].decode()
            entries = text.split("export LS_COLORS='")[1].split("'")[0]
            return dict(item.split("=") for item in entries.split(":"))

        ansi = rules("iris-nocturne-ansi.sh")
        self.assertEqual(ansi.keys(), rules("iris-nocturne.sh").keys())
        self.assertEqual(ansi["di"], "34")
        self.assertEqual(ansi["ln"], "36")
        self.assertEqual(ansi["*.png"], "91")
        self.assertEqual(ansi["*.zip"], "35")
        self.assertTrue(all(value.isdigit() for value in ansi.values()))

    def test_ghostty_gradient_preserves_original_colors_and_ansi(self):
        ports = generate_ports()
        theme = ports["ghostty/themes/iris-nocturne"].decode().splitlines()
        include = ports["ghostty/iris-nocturne-gradient.ghostty"].decode()
        palette, _ = source.load_dark_theme()
        self.assertEqual(
            [line for line in theme if line.startswith("palette = ")],
            [
                f"palette = {index}={color}"
                for index, color in enumerate(palette["ansi"])
            ],
        )
        self.assertNotIn("palette", include)
        # A config-file overrides the theme. An empty fill restores Ghostty's
        # default of dimming unfocused splits with the active background.
        effective = {}
        for line in theme + include.splitlines():
            if line and not line.startswith(("#", "palette = ")):
                key, value = line.split("=", 1)
                effective[key.strip()] = value.strip()
        self.assertEqual(
            effective,
            {
                "background": "#2C2457",
                "background-image": "backgrounds/iris-nocturne-dark.png",
                "foreground": "#F4F2F9",
                "cursor-color": "#9DA9FF",
                "cursor-text": "#2C255B",
                "selection-background": "#2F3768",
                "selection-foreground": "#F4F2F9",
                "search-background": "#4B3E7C",
                "search-foreground": "#F1E7FF",
                "search-selected-background": "#6A6196",
                "search-selected-foreground": "#FBF8FF",
                "split-divider-color": "#6E6A92",
                "unfocused-split-fill": "",
            },
        )

    def test_fastfetch_and_starship_roles(self):
        ports = generate_ports()
        colors = json.loads(ports["fastfetch/iris-nocturne.json"])
        self.assertEqual(colors["keys"], "blue")
        self.assertEqual(colors["hardware_title"], "bright_cyan")
        self.assertNotIn("modules", colors)
        theme = tomllib.loads(ports["starship/iris-nocturne.toml"].decode())
        palette = theme["palettes"]["iris-nocturne"]
        for name, role in {
            "prompt_error": "red",
            "prompt_success": "green",
            "directory": "member",
            "branch": "keyword",
            "python": "yellow",
        }.items():
            self.assertEqual(palette[name], palette[role])

    def test_manifest_lists_all_native_resources_and_only_runtime_files(self):
        outputs = generate_ports()
        doc = json.loads(outputs["manifest.json"])
        self.assertEqual(doc["schema"], 1)
        for key, tree in doc["trees"].items():
            root = PROJECT_ROOT / tree["root"]
            expected = {
                file.relative_to(root).as_posix()
                for file in root.rglob("*")
                if file.is_file() and file.name != ".DS_Store"
            }
            self.assertEqual(set(tree["files"]), expected, key)
        tree = doc["trees"]["neovim"]
        self.assertIn("queries/python/highlights.scm", tree["files"])
        self.assertIn("lua/iris_nocturne/windows.lua", tree["files"])
        outputs.pop("manifest.json")
        with (
            tempfile.TemporaryDirectory() as folder,
            self.assertRaisesRegex(ValueError, "missing"),
        ):
            manifest.render(outputs, Path(folder).resolve())

    def test_vscode_package_and_tracked_port_use_the_same_native_theme(self):
        name = "iris-nocturne-color-theme.json"
        self.assertEqual(
            generate_vscode()[f"vscode/{name}"],
            generate_ports()[f"vscode/themes/{name}"],
        )

    def test_manifest_rejects_omitted_runtime_files(self):
        folder, names = manifest.TREES["neovim"]
        files = [name for name in names if not name.endswith("windows.lua")]
        with (
            patch.dict(manifest.TREES, neovim=(folder, files)),
            self.assertRaisesRegex(ValueError, "unlisted.*windows.lua"),
        ):
            generate_ports()

    def test_style_slots_resolve_to_native_colors(self):
        outputs = generate_ports()
        styles = json.loads(outputs["starship/styles.json"])
        palette = tomllib.loads(
            outputs["starship/iris-nocturne.toml"].decode()
        )["palettes"]["iris-nocturne"]
        self.assertEqual(styles["directory"], "bold directory")
        self.assertEqual(styles["modified"], "changed")
        for style in styles.values():
            self.assertIn(style.split()[-1], palette)
        report = json.loads(outputs["fastfetch/iris-nocturne.json"])
        self.assertTrue(report["title_bold"])
        self.assertFalse(report["bright_color"])

    def test_public_ports_exclude_the_vsix(self):
        ports = generate_ports()
        self.assertFalse(any(path.endswith(".vsix") for path in ports))
