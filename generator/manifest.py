"""Public resource names for consumers of the checked-in Iris tree."""

import json
from pathlib import Path

from . import PROJECT_ROOT

# Consumers choose destinations. These paths are relative to the checkout.
FILES = {
    "starship": "ports/starship/iris-nocturne.toml",
    "starship_styles": "ports/starship/styles.json",
    "fastfetch": "ports/fastfetch/iris-nocturne.json",
    "ls_colors_ansi": "ports/ls-colors/iris-nocturne-ansi.sh",
    "ls_colors_rgb": "ports/ls-colors/iris-nocturne.sh",
    "ghostty_gradient": "ports/ghostty/iris-nocturne-gradient.ghostty",
    "ghostty": "ports/ghostty/themes/iris-nocturne",
    "background": "assets/backgrounds/iris-nocturne-dark.png",
    "bat": "ports/bat/iris-nocturne.tmTheme",
    "btop": "ports/btop/iris-nocturne.theme",
    "claude": "ports/claude-code/iris-nocturne.json",
    "codex": "ports/codex/iris-nocturne.tmTheme",
    "delta": "ports/delta/iris-nocturne.gitconfig",
    "fzf": "ports/fzf/iris-nocturne.sh",
    "lazygit": "ports/lazygit/iris-nocturne.yml",
    "lsd_colors": "ports/lsd/colors.yaml",
    "lsd_icons": "ports/lsd/icons.yaml",
    "zsh": "ports/zsh/iris-nocturne.zsh",
    "vscode": "ports/vscode/themes/iris-nocturne-color-theme.json",
}
MODULES = (
    "init",
    "palette",
    "semantic",
    "integrations",
    "fzf",
    "dashboard",
    "bufferline",
    "lualine",
    "windows",
)
LANGUAGES = ("cpp", "json", "markdown", "python", "rust", "toml", "yaml")
TREES = {
    "neovim": (
        "ports/neovim",
        [
            "README.md",
            "colors/iris-nocturne.lua",
            "plugin/iris-nocturne.lua",
            *(f"lua/iris_nocturne/{name}.lua" for name in MODULES),
            *(f"queries/{lang}/highlights.scm" for lang in LANGUAGES),
        ],
    ),
    "yazi": (
        "ports/yazi/iris-nocturne.yazi",
        [
            "README.md",
            "LICENSE",
            "LICENSE-tmtheme",
            "flavor.toml",
            "tmtheme.xml",
        ],
    ),
}


def render(outputs: dict[str, bytes], root: Path = PROJECT_ROOT) -> bytes:
    """Validate handwritten inputs and publish only declared resources."""
    paths = set(FILES.values())
    for folder, files in TREES.values():
        paths.update(f"{folder}/{name}" for name in files)
    generated = {"ports/" + name for name in outputs}
    if generated - paths:
        raise ValueError(f"unlisted exports: {sorted(generated - paths)}")
    for name in sorted(paths - generated):
        path = root / name
        if (
            path.resolve() != path
            or not path.is_file()
            or not path.stat().st_size
        ):
            raise ValueError(f"missing or linked resource: {name}")
    # Check both directions. Dropping a handwritten module from the manifest
    # would otherwise tell an updating installer to delete a working file.
    for folder, files in TREES.values():
        runtime = root / folder
        for path in runtime.rglob("*"):
            if path.is_file() and path.name != ".DS_Store":
                name = path.relative_to(runtime).as_posix()
                if name not in files:
                    raise ValueError(f"unlisted runtime file: {folder}/{name}")
    manifest = {
        "schema": 1,
        "files": FILES,
        "trees": {
            key: {"root": folder, "files": sorted(files)}
            for key, (folder, files) in TREES.items()
        },
    }
    return (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
