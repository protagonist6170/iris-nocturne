"""Check shared lazygit mappings and native loading in an isolated terminal."""

from contextlib import redirect_stderr
import io
import json
import os
from pathlib import Path
import select
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

if os.name == "posix":
    import fcntl
    import pty
    import termios

import build
from generator.ports import generate_ports
from generator.source import FileIcons
from generator.source import load_dark_theme
from generator.source import load_file_icons
from renderers import lazygit

THEME_PATH = "lazygit/iris-nocturne.yml"
SNACKS_PATH = Path(
    os.environ.get(
        "IRIS_SNACKS_PATH",
        str(
            Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share"))
            / "nvim/lazy/snacks.nvim"
        ),
    )
)


def terminal_rgb(color: str) -> bytes:
    """Format a palette RGB color as terminal escape parameters."""
    return ";".join(
        str(channel) for channel in bytes.fromhex(color[1:])
    ).encode()


class LazygitThemeTest(unittest.TestCase):
    def test_selected_palette(self):
        output = generate_ports()[THEME_PATH].decode()
        colors = load_dark_theme()[0]["colors"]
        self.assertIn(
            f'activeBorderColor: ["{colors["accent"]}", "bold"]', output
        )
        self.assertIn(
            f'inactiveBorderColor: ["{colors["terminal_panel_border"]}"]',
            output,
        )
        self.assertIn(
            f'searchingActiveBorderColor: ["{colors["keyword"]}", "bold"]',
            output,
        )
        self.assertIn('selectedLineFgColor: ["bold"]', output)
        self.assertIn(
            f'selectedLineBgColor: ["{colors["terminal_raised"]}"]', output
        )
        self.assertIn(
            "inactiveViewSelectedLineBgColor: ["
            f'"{colors["terminal_inactive"]}"]',
            output,
        )
        self.assertNotIn("nerdFontsVersion:", output)
        self.assertNotIn("showFileIcons:", output)
        self.assertNotIn("**/", output)

    def test_shared_glyphs_and_colors_reach_lazygit(self):
        colors = load_dark_theme()[0]["colors"]
        icons = lazygit.custom_icons(
            load_file_icons(colors), ["README.md", "Cargo.toml"]
        )
        for name, glyph, role in (
            ("README.md", "\ueaa4", "warning"),
            ("Cargo.toml", "\ueb29", "preprocessor"),
            ("node_modules", "\ueb29", "muted"),
        ):
            with self.subTest(name=name):
                self.assertEqual(
                    icons["filenames"][name],
                    {"icon": glyph, "color": colors[role]},
                )
        self.assertEqual(icons["extensions"][".py"]["icon"], "\ue606")
        self.assertEqual(icons["extensions"][".cs"]["icon"], "\U000f031b")
        self.assertTrue(
            all(name.startswith(".") for name in icons["extensions"])
        )

    def test_exact_names_precede_extensions_and_directories_win_name_conflicts(
        self,
    ):
        shared: FileIcons = {
            "files": [{"name": "special.py", "text": "F", "fg": "#123456"}],
            "dirs": [{"name": "special.py", "text": "D", "fg": "#234567"}],
            "exts": [{"name": "py", "text": "P", "fg": "#345678"}],
            "globs": [],
        }
        names = lazygit.custom_icons(
            shared, ["Special.PY", "Native.PY", "native.unknown"]
        )["filenames"]
        self.assertEqual(names["Special.PY"], {"icon": "D", "color": "#234567"})
        self.assertEqual(names["Native.PY"], {"icon": "P", "color": "#345678"})
        self.assertNotIn("native.unknown", names)

    def test_invalid_spellings_fail_before_writing(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spellings = root / "lazygit-filenames.toml"
            output_root = root / "output"
            for value in (["same", "same"], ["nested/name"], [".."], [1]):
                spellings.write_text("filenames = " + json.dumps(value))
                errors = io.StringIO()
                with (
                    self.subTest(value=value),
                    mock.patch.object(lazygit, "FILENAMES_PATH", spellings),
                    mock.patch(
                        "sys.argv",
                        [
                            "build.py",
                            "--target",
                            "ports",
                            "--output-root",
                            str(output_root),
                        ],
                    ),
                    redirect_stderr(errors),
                ):
                    self.assertEqual(build.main(), 1)
                    self.assertIn("basenames", errors.getvalue())
                    self.assertFalse(output_root.exists())


@unittest.skipUnless(
    os.name == "posix" and shutil.which("lazygit") and shutil.which("git"),
    "POSIX, lazygit and git required",
)
class LazygitIntegrationTest(unittest.TestCase):
    @unittest.skipUnless(
        shutil.which("nvim") and (SNACKS_PATH / "lua/snacks").is_dir(),
        "nvim and installed Snacks runtime required (IRIS_SNACKS_PATH)",
    )
    def test_snacks_theme_entrypoints_and_parent_editing(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            repo = root / "repo"
            env = {
                "PATH": os.environ.get("PATH", os.defpath),
                "HOME": directory,
                "XDG_CONFIG_HOME": str(root / "config"),
                "XDG_CACHE_HOME": str(root / "cache"),
                "XDG_STATE_HOME": str(root / "state"),
                "XDG_DATA_HOME": str(root / "data"),
                "CONFIG_DIR": str(root / "config/lazygit"),
                "NVIM_LOG_FILE": str(root / "nvim.log"),
                "GIT_CONFIG_GLOBAL": os.devnull,
                "GIT_CONFIG_NOSYSTEM": "1",
                "TERM": "xterm-256color",
                "COLORTERM": "truecolor",
                "LANG": "en_US.UTF-8",
            }
            shutil.copytree(
                SNACKS_PATH,
                root / "snacks",
                ignore=shutil.ignore_patterns(".git"),
            )
            subprocess.run(
                ["git", "init", "-q", str(repo)], env=env, check=True
            )
            (repo / "README.md").write_text("original\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=repo, env=env, check=True)
            subprocess.run(
                [
                    "git",
                    "-c",
                    "user.name=Iris",
                    "-c",
                    "user.email=iris@example.invalid",
                    "commit",
                    "-qm",
                    "fixture",
                ],
                cwd=repo,
                env=env,
                check=True,
            )
            (repo / "README.md").write_text("updated\n", encoding="utf-8")
            (root / "theme.yml").write_bytes(generate_ports()[THEME_PATH])
            (root / "base.yml").write_text(
                "disableStartupPopups: true\n"
                "gui:\n  language: en\n  colorScheme: dark\n"
                '  nerdFontsVersion: "3"\n  showFileIcons: true\n'
                "git:\n  autoFetch: false\n  autoForwardBranches: none\n"
                "update:\n  method: never\nos:\n  editPreset: nvim-remote\n",
                encoding="utf-8",
            )
            result = subprocess.run(
                [
                    "nvim",
                    "--headless",
                    "-u",
                    "NONE",
                    "-l",
                    str(Path(__file__).with_name("neovim_test.lua")),
                    str(root),
                    str(root / "snacks"),
                ],
                cwd=root,
                env=env,
                capture_output=True,
                check=False,
                text=True,
                timeout=40,
            )
            output = result.stdout + result.stderr
            self.assertEqual(result.returncode, 0, output)
            self.assertIn("parent editing passed", output)

    @unittest.skipUnless(
        shutil.which("bat") and shutil.which("delta"),
        "bat and delta required for native diff rendering",
    )
    def test_native_theme_icons_search_and_renderer_switch(self):
        colors = load_dark_theme()[0]["colors"]
        background_rgb16 = "/".join(
            f"{channel:02x}" * 2
            for channel in bytes.fromhex(colors["background"][1:])
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            repo = root / "repo"
            env = {
                "PATH": os.environ.get("PATH", os.defpath),
                "HOME": directory,
                "XDG_CONFIG_HOME": str(root / ".config"),
                "XDG_CACHE_HOME": str(root / "cache"),
                "XDG_STATE_HOME": str(root / "state"),
                "XDG_DATA_HOME": str(root / "data"),
                "CONFIG_DIR": str(root / ".config/lazygit"),
                "GIT_CONFIG_GLOBAL": os.devnull,
                "GIT_CONFIG_NOSYSTEM": "1",
                "TERM": "xterm-256color",
                "COLORTERM": "truecolor",
                "LANG": "en_US.UTF-8",
            }
            subprocess.run(
                ["git", "init", "-q", str(repo)], env=env, check=True
            )
            for name in (
                "README.md",
                "Cargo.toml",
                "src/main.py",
                "tests/test.py",
            ):
                path = repo / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("hello original world\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=repo, env=env, check=True)
            subprocess.run(
                [
                    "git",
                    "-c",
                    "user.name=Iris",
                    "-c",
                    "user.email=iris@example.invalid",
                    "commit",
                    "-qm",
                    "fixture",
                ],
                cwd=repo,
                env=env,
                check=True,
            )
            (repo / "README.md").write_text(
                "hello updated world\n", encoding="utf-8"
            )
            (repo / "Cargo.toml").write_text("updated\n", encoding="utf-8")
            outputs = generate_ports()
            (root / "theme.yml").write_bytes(outputs[THEME_PATH])
            bat_source = root / "bat-source"
            (bat_source / "themes").mkdir(parents=True)
            (bat_source / "themes/iris-nocturne.tmTheme").write_bytes(
                outputs["bat/iris-nocturne.tmTheme"]
            )
            (root / "delta.gitconfig").write_bytes(
                outputs["delta/iris-nocturne.gitconfig"]
            )
            (root / ".gitconfig").write_text(
                f'[include]\n  path = "{root}/delta.gitconfig"\n'
                "[delta]\n  features = iris-nocturne\n",
                encoding="utf-8",
            )
            env.update(
                GIT_CONFIG_GLOBAL=str(root / ".gitconfig"),
                BAT_CONFIG_PATH=os.devnull,
                BAT_CACHE_PATH=str(root / "bat-cache"),
            )
            subprocess.run(
                ["bat", "cache", "--build", "--source", str(bat_source)],
                env=env,
                check=True,
                capture_output=True,
            )
            (root / "base.yml").write_text(
                "disableStartupPopups: true\n"
                "gui:\n  language: en\n  colorScheme: dark\n"
                '  nerdFontsVersion: "3"\n  showFileIcons: true\n'
                "git:\n  autoFetch: false\n  autoRefresh: false\n"
                "  autoForwardBranches: none\n"
                "  diffRenderers:\n    - name: delta\n"
                "      command: delta --paging=never\n"
                "    - name: raw\n      type: rawGit\n"
                "      args: [--word-diff]\n"
                "update:\n  method: never\n",
                encoding="utf-8",
            )
            env["LG_CONFIG_FILE"] = f"{root}/base.yml,{root}/theme.yml"
            master, slave = pty.openpty()
            fcntl.ioctl(
                slave, termios.TIOCSWINSZ, struct.pack("HHHH", 48, 160, 0, 0)
            )
            process = subprocess.Popen(
                [
                    sys.executable,
                    "-I",
                    str(Path(__file__).with_name("launch.py")),
                    str(slave),
                    str(repo),
                ],
                pass_fds=(slave,),
                env=env,
            )
            os.close(slave)
            output = bytearray()

            def wait_for(expected):
                deadline = time.monotonic() + 15
                while time.monotonic() < deadline:
                    if select.select([master], [], [], 0.1)[0]:
                        try:
                            chunk = os.read(master, 65536)
                        except OSError:
                            break
                        if not chunk:
                            break
                        output.extend(chunk)
                        if b"\x1b]11;?" in chunk:
                            os.write(
                                master,
                                (
                                    f"\x1b]11;rgb:{background_rgb16}\x1b\\"
                                ).encode(),
                            )
                        if expected in output:
                            return
                self.fail(f"Missing {expected!r}; terminal: {output[-1500:]!r}")

            try:
                wait_for("\ueaa4".encode())  # Shared README book.
                wait_for("\ueb29".encode())  # Cargo.toml package purpose.
                self.assertIn(terminal_rgb(colors["accent"]), output)
                wait_for(terminal_rgb(colors["terminal_panel_border"]))
                self.assertIn(terminal_rgb(colors["terminal_raised"]), output)
                os.write(master, b"/README\r")
                wait_for(b"Filter: matches")
                wait_for(terminal_rgb(colors["keyword"]))
                wait_for(b"48;2;" + terminal_rgb(colors["terminal_diff_add"]))
                wait_for(
                    b"48;2;"
                    + terminal_rgb(colors["terminal_diff_add_emphasis"])
                )
                os.write(master, b"|")
                wait_for(b"{+updated+}")
                self.assertIn(b"[-original-]", output)
                os.write(master, b"qq")
                # Keep draining: terminal restoration can exceed the PTY buffer.
                deadline = time.monotonic() + 5
                while process.poll() is None and time.monotonic() < deadline:
                    if select.select([master], [], [], 0.1)[0]:
                        try:
                            os.read(master, 65536)
                        except OSError:
                            break
                process.wait(timeout=1)
                self.assertEqual(process.returncode, 0)
            finally:
                if process.poll() is None:
                    process.kill()
                    process.wait(timeout=5)
                os.close(master)


if __name__ == "__main__":
    unittest.main()
