"""Assemble and validate all theme resources before writing any files."""

from pathlib import Path
import tomllib

from renderers import (
    btop,
    claude,
    delta,
    fzf,
    ghostty,
    herdr,
    lazygit,
    ls_colors,
    lsd,
    neovim,
    starship,
    textmate,
    vscode,
    yazi,
    zsh,
)

from . import source
from .managed_blocks import replace_block


def generate(
    source_home: Path | None = None, *, dotfiles_only: bool = False,
    package_vscode: bool = True,
) -> dict[str, bytes]:
    """Render resources, preserving marked blocks in supplied configurations.

    Without an existing configuration, export a standalone marked theme block.
    All TOML is validated before any caller writes the returned resources.
    """
    palette, rules = source.load_dark_theme()
    terminal_colors = palette["colors"]
    # Add application-specific colors only to the exports that consume them.
    colors = {
        role: color
        for role, color in terminal_colors.items()
        if not role.startswith(("terminal_", "editor_"))
    }
    editor_colors = {
        role: color for role, color in terminal_colors.items()
        if not role.startswith("terminal_")
    }
    file_icons = source.load_file_icons(colors)
    ansi = palette["ansi"]
    xml = textmate.textmate_theme(terminal_colors, rules)
    text_outputs = {
        ".config/zsh/themes/iris-nocturne.zsh": zsh.shell_styles(colors),
        ".config/fzf/iris-nocturne.sh": fzf.shell_colors(terminal_colors),
        ".config/lsd/colors.yaml": lsd.color_theme(colors),
        ".config/lsd/icons.yaml": lsd.icon_theme(file_icons),
        ".config/lazygit/themes/iris-nocturne.yml": lazygit.lazygit_theme(
            terminal_colors, file_icons
        ),
        ".claude/themes/iris-nocturne.json": claude.claude_theme(
            terminal_colors, ansi
        ),
        ".config/ghostty/themes/iris-nocturne": ghostty.ghostty_theme(
            terminal_colors, ansi
        ),
        ".config/nvim/lua/iris_nocturne/palette.lua": neovim.neovim_palette(
            {
                role: color
                for role, color in terminal_colors.items()
                if not role.startswith("terminal_blame_")
            },
            ansi,
        ),
        ".config/yazi/flavors/iris-nocturne.yazi/flavor.toml": (
            yazi.yazi_flavor(terminal_colors, file_icons)
        ),
        ".config/btop/themes/iris-nocturne.theme": btop.btop_theme(
            terminal_colors
        ),
        ".config/git/themes/iris-nocturne.gitconfig": delta.delta_feature(
            terminal_colors
        ),
    }
    for relative, block in {
        ".config/starship.toml": starship.starship_palette(colors, ansi),
        ".config/herdr/config.toml": herdr.herdr_colors(terminal_colors),
    }.items():
        config_path = (
            source_home / relative if source_home is not None else None
        )
        try:
            config = (
                config_path.read_bytes().decode("utf-8")
                if config_path is not None and config_path.exists()
                else None
            )
            text_outputs[relative] = replace_block(
                config,
                block,
                preserve_disabled=relative == ".config/herdr/config.toml",
            )
        except ValueError as error:
            raise ValueError(f"{relative}: {error}") from error
    for relative, config in text_outputs.items():
        if relative.endswith(".toml"):
            tomllib.loads(config)
    outputs = {
        name: text.encode("utf-8") for name, text in text_outputs.items()
    }
    outputs[".config/bat/themes/iris-nocturne.tmTheme"] = xml
    outputs[".config/yazi/flavors/iris-nocturne.yazi/tmtheme.xml"] = xml
    outputs[".codex/themes/iris-nocturne.tmTheme"] = xml
    if not dotfiles_only:
        outputs[".config/ls-colors/iris-nocturne.sh"] = ls_colors.shell_colors(colors).encode()
        if package_vscode:
            outputs.update(vscode.resources(editor_colors, ansi, rules))
        else:
            outputs["vscode/iris-nocturne-color-theme.json"] = vscode.color_theme(
                editor_colors, ansi, rules
            )
    return outputs
