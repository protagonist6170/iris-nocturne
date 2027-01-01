"""Render the starship theme format from shared colors."""

import json

PROMPT_ROLES = {
    "prompt_success": "green",
    "prompt_error": "red",
    "os_symbol": "blue",
    "user": "yellow",
    "root_user": "red",
    "host": "green",
    "directory": "member",
    "read_only": "red",
    "branch": "keyword",
    "commit": "keyword",
    "repository_state": "yellow",
    "cpp": "blue",
    "python": "yellow",
    "rust": "string",
    "zig": "keyword",
    "cuda": "green",
    "cmake": "hint",
    "environment": "green",
    "nix_shell": "blue",
    "docker": "type",
    "container": "hint",
    "jobs": "blue",
    "battery_low": "red",
    "exit_failure": "red",
    "duration": "yellow",
}


def styles() -> str:
    """Expose emphasis separately so the palette remains native TOML."""
    slots = {name: f"bold {name}" for name in PROMPT_ROLES}
    slots.update(
        {
            "conflict": "bold error",
            "staged": "added",
            "modified": "changed",
            "untracked": "warning",
            "deleted": "deleted",
            "renamed": "changed",
            "typechanged": "changed",
            "stashed": "muted",
            "ahead": "hint",
            "behind": "warning",
            "diverged": "warning",
        }
    )
    return json.dumps(slots, indent=2) + "\n"


def starship_palette(colors: dict[str, str], ansi: list[str]) -> str:
    """Build only colors, retaining the user's prompt and module settings."""
    ansi_names = (
        "black",
        "red",
        "green",
        "yellow",
        "blue",
        "purple",
        "cyan",
        "white",
        "bright-black",
        "bright-red",
        "bright-green",
        "bright-yellow",
        "bright-blue",
        "bright-purple",
        "bright-cyan",
        "bright-white",
    )
    aliases = {
        "mauve": "keyword",
        "lavender": "function",
        "pink": "constant",
        "peach": "string",
        "rosewater": "string",
        "maroon": "number",
        "flamingo": "number",
        "teal": "hint",
        "sky": "member",
        "sapphire": "type",
        "base": "background",
        "crust": "background",
        "mantle": "surface",
        "surface0": "raised",
        "surface1": "border",
        "surface2": "selection",
        "overlay0": "subtle",
        "overlay1": "comment",
        "overlay2": "muted",
        "subtext0": "comment",
        "subtext1": "muted",
        "text": "foreground",
    }
    lines = [
        "[palettes.iris-nocturne]",
        "# Shared semantic colors.",
    ]
    lines.extend(f'{key} = "{value}"' for key, value in colors.items())
    lines.extend(["", "# ANSI 0-15, shared with the terminal theme."])
    lines.extend(
        f'{key} = "{value}"  # ansi[{index}]'
        for index, (key, value) in enumerate(zip(ansi_names, ansi, strict=True))
    )
    lines.extend(
        [
            f'magenta = "{ansi[5]}"  # ansi[5], alias of purple',
            (
                f'bright-magenta = "{ansi[13]}"'
                "  # ansi[13], alias of bright-purple"
            ),
            "",
            "# Prompt roles for module styles.",
        ]
    )
    palette = colors | dict(zip(ansi_names, ansi, strict=True))
    lines.extend(
        f'{name} = "{palette[role]}"  # {role}'
        for name, role in PROMPT_ROLES.items()
    )
    lines.extend(
        ["", "# Compatibility aliases for existing Catppuccin style strings."]
    )
    lines.extend(
        f'{key} = "{colors[role]}"  # {role}' for key, role in aliases.items()
    )
    return "\n".join(lines) + "\n"
