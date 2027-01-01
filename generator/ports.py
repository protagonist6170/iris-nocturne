"""Assemble and validate all theme resources before writing any files."""

from pathlib import Path
import tomllib

from renderers import btop
from renderers import claude
from renderers import delta
from renderers import fastfetch
from renderers import fzf
from renderers import ghostty
from renderers import lazygit
from renderers import ls_colors
from renderers import lsd
from renderers import neovim
from renderers import starship
from renderers import textmate
from renderers import vscode
from renderers import yazi
from renderers import zsh

from . import manifest
from . import source


def _editor_colors(colors: dict[str, str]) -> dict[str, str]:
    # Neovim also uses these terminal roles for fixed editor UI colors.
    shared = {
        "terminal_border",
        "terminal_match_text",
        "terminal_raised",
        "terminal_surface",
    }
    return {
        key: value
        for key, value in colors.items()
        if not key.startswith("terminal_") or key in shared
    }


def generate_vscode() -> dict[str, bytes]:
    palette, rules = source.load_dark_theme()
    return vscode.resources(
        _editor_colors(palette["colors"]), palette["ansi"], rules
    )


def generate_ports() -> dict[str, bytes]:
    palette, rules = source.load_dark_theme()
    terminal_colors = palette["colors"]
    # Add application-specific colors only to the exports that consume them.
    colors = {
        role: color
        for role, color in terminal_colors.items()
        if not role.startswith(("terminal_", "editor_"))
    }
    file_icons = source.load_file_icons(colors)
    ansi = palette["ansi"]
    xml = textmate.textmate_theme(terminal_colors, rules)
    text_outputs = {
        "starship/styles.json": starship.styles(),
        "zsh/iris-nocturne.zsh": zsh.shell_styles(colors),
        "fastfetch/iris-nocturne.json": fastfetch.ansi_colors(),
        "ghostty/iris-nocturne-gradient.ghostty": ghostty.gradient(
            terminal_colors
        ),
        "ls-colors/iris-nocturne-ansi.sh": ls_colors.shell_colors(
            colors, ansi=True
        ),
        "fzf/iris-nocturne.sh": fzf.shell_colors(terminal_colors),
        "lsd/colors.yaml": lsd.color_theme(colors),
        "lsd/icons.yaml": lsd.icon_theme(file_icons),
        "lazygit/iris-nocturne.yml": lazygit.lazygit_theme(
            terminal_colors, file_icons
        ),
        "claude-code/iris-nocturne.json": claude.claude_theme(
            terminal_colors, ansi
        ),
        "ghostty/themes/iris-nocturne": ghostty.ghostty_theme(
            terminal_colors, ansi
        ),
        "neovim/lua/iris_nocturne/palette.lua": neovim.neovim_palette(
            {
                role: color
                for role, color in terminal_colors.items()
                if not role.startswith(
                    (
                        "terminal_blame_",
                        "terminal_panel_",
                        "terminal_message_",
                        "terminal_gradient_",
                    )
                )
            },
            ansi,
        ),
        "yazi/iris-nocturne.yazi/flavor.toml": (
            yazi.yazi_flavor(terminal_colors, file_icons)
        ),
        "btop/iris-nocturne.theme": btop.btop_theme(terminal_colors),
        "delta/iris-nocturne.gitconfig": delta.delta_feature(terminal_colors),
        "ls-colors/iris-nocturne.sh": ls_colors.shell_colors(colors),
        "starship/iris-nocturne.toml": starship.starship_palette(colors, ansi),
    }
    for relative, config in text_outputs.items():
        if relative.endswith(".toml"):
            tomllib.loads(config)
    outputs = {
        name: text.encode("utf-8") for name, text in text_outputs.items()
    }
    outputs["bat/iris-nocturne.tmTheme"] = xml
    outputs["yazi/iris-nocturne.yazi/tmtheme.xml"] = xml
    outputs["codex/iris-nocturne.tmTheme"] = xml
    outputs["vscode/themes/iris-nocturne-color-theme.json"] = (
        vscode.color_theme(_editor_colors(terminal_colors), ansi, rules)
    )
    outputs["manifest.json"] = manifest.render(outputs)
    return outputs


def check_layout(root: Path, outputs: dict[str, bytes]) -> None:
    """Reject stale files in the mixed generated and hand-written tree."""
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(root).as_posix()
        if relative in outputs or path.name == ".DS_Store":
            continue
        if path.suffix == ".md" or path.name.startswith("LICENSE"):
            continue
        if (
            relative.startswith("neovim/")
            and path.suffix in {".lua", ".scm"}
            and path.name != "palette.lua"
        ):
            continue
        if relative.startswith("vscode/extension/") and path.suffix in {
            ".js",
            ".json",
            ".css",
            ".png",
            ".svg",
        }:
            continue
        if relative == "yazi/iris-nocturne.yazi/preview.png":
            continue
        raise ValueError(
            f"unexpected port file: {relative} (remove stale exports manually)"
        )
