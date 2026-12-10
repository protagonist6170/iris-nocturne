"""Export theme resources to an explicit directory using Python 3.11+."""

import argparse
import io
import os
import pathlib
import re
import subprocess
import sys
import tomllib
import uuid

import theme_source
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

BEGIN = "# BEGIN GENERATED iris-nocturne"
END = "# END GENERATED iris-nocturne"


def _toml_table_at_end(prefix: str, probe: str) -> tuple[str | int, ...]:
    """Locate a relative assignment at this point, including array-table indices."""
    document = tomllib.loads(prefix + f"{probe} = true\n")

    pending = [((), document)]
    while pending:
        path, value = pending.pop()
        if isinstance(value, dict):
            if probe in value:
                return path
            children = value.items()
        elif isinstance(value, list):
            children = enumerate(value)
        else:
            continue
        pending.extend(((*path, key), child) for key, child in children)
    raise ValueError("END must follow a complete TOML statement")


def replace_block(
    config: str, block: str, *, preserve_disabled: bool = False
) -> str:
    """Replace one marked region, preserving the text outside its markers.

    With preserve_disabled, keep a fully commented Herdr override disabled.
    """
    lines = list(io.StringIO(config, newline="\n"))
    starts = [i for i, line in enumerate(lines) if line.rstrip("\r\n") == BEGIN]
    ends = [i for i, line in enumerate(lines) if line.rstrip("\r\n") == END]
    if len(starts) != 1 or len(ends) != 1 or starts[0] >= ends[0]:
        raise ValueError("expected exactly one ordered BEGIN/END theme block")
    start, end = starts[0], ends[0]
    prefix = "".join(lines[: start + 1])
    try:
        tomllib.loads(prefix)
    except tomllib.TOMLDecodeError as error:
        raise ValueError(
            f"BEGIN on line {start + 1} must follow a complete TOML statement: {error}"
        ) from error
    if preserve_disabled:
        body = lines[start + 1 : end]
        disabled = any(
            re.fullmatch(
                r"\s*#\s*\[theme\.custom\]\s*(?:#.*)?", line.rstrip("\r\n")
            )
            for line in body
        )
        if disabled:
            if any(
                line.strip() and not line.lstrip().startswith("#")
                for line in body
            ):
                raise ValueError("theme.custom must be fully commented out")
            block = "".join(
                "# " + line if line.strip() else line
                for line in block.splitlines(keepends=True)
            )
    newline = "\r\n" if lines[start].endswith("\r\n") else "\n"
    replacement = prefix + block.replace("\r\n", "\n").replace("\n", newline)
    following = (line.strip(" \t\r\n") for line in lines[end + 1 :])
    next_statement = next(
        (line for line in following if line and not line.startswith("#")), ""
    )
    if next_statement and not next_statement.startswith("["):
        # A key before the next table header inherits the table active at END.
        probe = uuid.uuid4().hex
        if _toml_table_at_end("".join(lines[:end]), probe) != _toml_table_at_end(
            replacement, probe
        ):
            raise ValueError(
                f"END on line {end + 1} would move the following setting to a "
                "different TOML table. Move the markers after this table's "
                "settings, before the next table header or at end of file."
            )
    result = replacement + "".join(lines[end:])
    tomllib.loads(result)
    return result


def generate(
    source_home: pathlib.Path | None = None, *, include_vscode: bool = True
) -> dict[str, bytes]:
    """Render resources, preserving marked blocks in supplied configurations.

    Without an existing configuration, export a standalone marked theme block.
    All TOML is validated before any caller writes the returned resources.
    """
    palette, rules = theme_source.load_dark_theme()
    # Add application-specific colors only to the exports that consume them.
    colors = {
        role: color
        for role, color in palette["colors"].items()
        if not role.startswith(("terminal_", "editor_"))
    }
    editor_colors = colors | {"editor_current_line": palette["colors"]["editor_current_line"]}
    file_icons = theme_source.load_file_icons(colors)
    ansi = palette["ansi"]
    xml = textmate.textmate_theme(colors, rules)
    text_outputs = {
        ".config/zsh/themes/iris-nocturne.zsh": zsh.shell_styles(colors),
        ".config/fzf/iris-nocturne.sh": fzf.shell_colors(palette["colors"]),
        ".config/lsd/colors.yaml": lsd.color_theme(colors),
        ".config/lsd/icons.yaml": lsd.icon_theme(file_icons),
        ".config/lazygit/themes/iris-nocturne.yml": lazygit.lazygit_theme(
            palette["colors"], file_icons
        ),
        ".config/ls-colors/iris-nocturne.sh": ls_colors.shell_colors(colors),
        ".claude/themes/iris-nocturne.json": claude.claude_theme(
            palette["colors"], ansi
        ),
        ".config/ghostty/themes/iris-nocturne": ghostty.ghostty_theme(
            colors, ansi
        ),
        ".config/nvim/lua/iris_nocturne/palette.lua": neovim.neovim_palette(
            editor_colors
            | {
                role: palette["colors"][role]
                for role in (
                    "terminal_surface",
                    "terminal_raised",
                    "terminal_selection",
                    "terminal_border",
                )
            },
            ansi,
        ),
        ".config/yazi/flavors/iris-nocturne.yazi/flavor.toml": (
            yazi.yazi_flavor(palette["colors"], file_icons)
        ),
        ".config/btop/themes/iris-nocturne.theme": btop.btop_theme(
            palette["colors"]
        ),
        ".config/git/themes/iris-nocturne.gitconfig": delta.delta_feature(
            palette["colors"]
        ),
    }
    for relative, block in {
        ".config/starship.toml": starship.starship_palette(colors, ansi),
        ".config/herdr/config.toml": herdr.herdr_colors(palette["colors"]),
    }.items():
        config_path = (
            source_home / relative if source_home is not None else None
        )
        try:
            config = (
                config_path.read_bytes().decode("utf-8")
                if config_path is not None and config_path.exists()
                else f"{BEGIN}\n{END}\n"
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
    if include_vscode:
        outputs.update(vscode.resources(editor_colors, ansi, rules))
    return outputs


def show_dotfiles_diff(path: pathlib.Path, relative: str, expected: bytes) -> None:
    """Compare the current file with the rendered bytes on standard input."""
    exists = path.exists()
    if exists and not path.is_file():
        raise ValueError(f"expected a regular file: {path}")
    if not exists:
        print(f"Missing: home/{relative}", flush=True)
    result = subprocess.run(
        [
            "diff", "-u", "-L", f"home/{relative}", "-L", f"generated/{relative}",
            path if exists else os.devnull, "-",
        ],
        input=expected,
    )
    if result.returncode not in (0, 1):
        raise OSError(f"diff failed for {relative}")


def main() -> int:
    """Check or export only within an explicitly named destination."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-root",
        type=pathlib.Path,
        required=True,
        help="export root for home-relative configs and theme packages",
    )
    parser.add_argument(
        "--source-root",
        type=pathlib.Path,
        help="read existing Starship/Herdr configs here (default: output root)",
    )
    parser.add_argument(
        "--check", action="store_true", help="compare without writing"
    )
    parser.add_argument(
        "--target", choices=("all", "dotfiles"), default="all",
        help="resources to export or check (default: all)",
    )
    args = parser.parse_args()
    dotfiles = args.target == "dotfiles"
    output_root = args.output_root.resolve()
    try:
        source_root = (args.source_root or output_root).resolve()
        if not source_root.is_dir() and (
            args.source_root is not None or (dotfiles and args.check)
        ):
            raise ValueError(f"source root is not a directory: {source_root}")
        outputs = generate(source_root, include_vscode=not dotfiles)
        different = []
        for relative, data in outputs.items():
            target = output_root / relative
            if target.is_file() and target.read_bytes() == data:
                continue
            different.append(relative)
        if args.check:
            if dotfiles:
                for relative in sorted(different):
                    show_dotfiles_diff(output_root / relative, relative, outputs[relative])
                print(f"{len(different)} of {len(outputs)} dotfiles theme exports differ.")
                return int(bool(different))
            if different:
                print(
                    "Theme output differs:\n  " + "\n  ".join(different),
                    file=sys.stderr,
                )
                return 1
            print(f"Theme outputs match ({len(outputs)} files).")
            return 0
        for relative in different:
            target = output_root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(outputs[relative])
        print(f"Generated {len(different)} changed files in {output_root}.")
        return 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Theme build failed: {error}", file=sys.stderr)
        return 2 if dotfiles and args.check else 1


if __name__ == "__main__":
    sys.exit(main())
