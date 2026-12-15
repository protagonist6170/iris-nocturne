"""Map the native exports to independently installable, tracked resources."""

from pathlib import Path

from .exports import generate

_PORT_PATHS = {
    ".config/ghostty/themes/iris-nocturne": "ghostty/themes/iris-nocturne",
    ".config/nvim/lua/iris_nocturne/palette.lua": "neovim/lua/iris_nocturne/palette.lua",
    ".config/bat/themes/iris-nocturne.tmTheme": "bat/iris-nocturne.tmTheme",
    ".config/git/themes/iris-nocturne.gitconfig": "delta/iris-nocturne.gitconfig",
    ".config/btop/themes/iris-nocturne.theme": "btop/iris-nocturne.theme",
    ".config/lazygit/themes/iris-nocturne.yml": "lazygit/iris-nocturne.yml",
    ".config/starship.toml": "starship/iris-nocturne.toml",
    ".config/herdr/config.toml": "herdr/iris-nocturne.toml",
    ".config/yazi/flavors/iris-nocturne.yazi/flavor.toml": "yazi/iris-nocturne.yazi/flavor.toml",
    ".config/yazi/flavors/iris-nocturne.yazi/tmtheme.xml": "yazi/iris-nocturne.yazi/tmtheme.xml",
    ".config/lsd/icons.yaml": "lsd/icons.yaml",
    ".config/lsd/colors.yaml": "lsd/colors.yaml",
    ".config/ls-colors/iris-nocturne.sh": "ls-colors/iris-nocturne.sh",
    ".config/fzf/iris-nocturne.sh": "fzf/iris-nocturne.sh",
    ".config/zsh/themes/iris-nocturne.zsh": "zsh/iris-nocturne.zsh",
    ".codex/themes/iris-nocturne.tmTheme": "codex/iris-nocturne.tmTheme",
    ".claude/themes/iris-nocturne.json": "claude-code/iris-nocturne.json",
    "vscode/iris-nocturne-color-theme.json": "vscode/themes/iris-nocturne-color-theme.json",
}


def generate_ports() -> dict[str, bytes]:
    # Never read a personal TOML file when producing public snippets.
    exports = generate(package_vscode=False)
    unexpected = exports.keys() - _PORT_PATHS.keys()
    if unexpected:
        raise ValueError(f"missing port destinations for {sorted(unexpected)}")
    return {dest: exports[src] for src, dest in _PORT_PATHS.items()}


def check_layout(root: Path, outputs: dict[str, bytes]) -> None:
    """Reject stale theme files and links before writing. Never prune user files."""
    for name in outputs:
        path = root
        for part in Path(name).parts:
            path = path / part
            if path.is_symlink():
                raise ValueError(f"refusing linked port path: {path}")

    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(root).as_posix()
        if relative in outputs or path.name == ".DS_Store":
            continue
        if path.suffix == ".md" or path.name.startswith("LICENSE"):
            continue
        if relative.startswith("neovim/") and path.suffix in {".lua", ".scm"} and path.name != "palette.lua":
            continue
        if relative.startswith("vscode/extension/") and path.suffix in {
            ".js", ".json", ".css", ".png", ".svg"
        }:
            continue
        if relative == "yazi/iris-nocturne.yazi/preview.png":
            continue
        raise ValueError(f"unexpected port file: {relative} (remove stale exports manually)")
