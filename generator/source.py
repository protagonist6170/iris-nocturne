"""Load shared dark inputs and resolve syntax rules for native renderers."""

import json
from pathlib import Path
import re
import tomllib
from typing import TypedDict, TypeGuard
import unicodedata

from . import PROJECT_ROOT

THEME_DIR = PROJECT_ROOT / "theme"


def _load_json(name: str) -> object:
    try:
        return json.loads((THEME_DIR / name).read_text(encoding="utf-8"))
    except ValueError as error:
        raise ValueError(f"{name}: {error}") from error


def load_toml(path: Path) -> dict[str, object]:
    """Read a TOML table whose values still need domain validation."""
    try:
        return tomllib.loads(path.read_text(encoding="utf-8"))
    except ValueError as error:
        raise ValueError(f"{path.name}: {error}") from error


class Palette(TypedDict):
    colors: dict[str, str]
    ansi: list[str]


def _is_rgb(value: object) -> TypeGuard[str]:
    return (
        isinstance(value, str)
        and re.fullmatch(r"#[0-9a-fA-F]{6}", value) is not None
    )


def _is_palette(value: object) -> TypeGuard[Palette]:
    if not isinstance(value, dict):
        return False
    colors = value.get("colors")
    ansi = value.get("ansi")
    return (
        isinstance(colors, dict)
        and bool(colors)
        and all(
            isinstance(role, str) and _is_rgb(color)
            for role, color in colors.items()
        )
        and isinstance(ansi, list)
        and len(ansi) == 16
        and all(_is_rgb(color) for color in ansi)
    )


def is_icon_glyph(value: object) -> TypeGuard[str]:
    """Accept one printable character, including Nerd Font private-use icons."""
    return (
        isinstance(value, str)
        and len(value) == 1
        and (value.isprintable() or unicodedata.category(value) == "Co")
    )


class FileIcon(TypedDict):
    """A resolved glyph and color, matched by name or Yazi URL glob."""

    name: str
    text: str
    fg: str


class FileIcons(TypedDict):
    dirs: list[FileIcon]
    files: list[FileIcon]
    exts: list[FileIcon]
    globs: list[FileIcon]


def _add_icon(
    table: dict[str, FileIcon],
    name: object,
    text: object,
    color: object,
    origin: str,
) -> None:
    if (
        not isinstance(name, str)
        or not name
        or not name.isprintable()
        or not is_icon_glyph(text)
        or not _is_rgb(color)
    ):
        raise ValueError(
            f"{origin} requires a name, single glyph and RGB color"
        )
    key = name.lower()
    previous = table.get(key)
    if previous is not None and (
        previous["text"] != text or previous["fg"].lower() != color.lower()
    ):
        raise ValueError(f"{origin} has conflicting icons for {key!r}")
    table[key] = {"name": key, "text": text, "fg": color}


def _base_icons(entries: object, category: str) -> dict[str, FileIcon]:
    if not isinstance(entries, list):
        raise ValueError(f"icons/base.toml requires a {category} list")
    icons: dict[str, FileIcon] = {}
    for index, item in enumerate(entries):
        origin = f"icons/base.toml {category}[{index}]"
        if not isinstance(item, dict) or set(item) != {"name", "text", "fg"}:
            raise ValueError(f"{origin} requires name, text and fg fields")
        _add_icon(icons, item["name"], item["text"], item["fg"], origin)
    return icons


def load_file_icons(colors: dict[str, str]) -> FileIcons:
    """Apply shared purpose rules over the retained language icon mappings.

    Names are normalized for shared consumers. Yazi additionally receives globs;
    lsd uses explicit names, and lazygit adds known case-sensitive spellings.
    """
    source = load_toml(THEME_DIR / "icons/base.toml")
    if set(source) != {"files", "exts"}:
        raise ValueError("icons/base.toml requires only files and exts lists")
    files = _base_icons(source["files"], "files")
    exts = _base_icons(source["exts"], "exts")
    overrides: dict[str, dict[str, FileIcon]] = {
        "dirs": {},
        "files": {},
        "exts": {},
        "globs": {},
    }
    purposes = load_toml(THEME_DIR / "icons/purposes.toml")
    for purpose, rule in purposes.items():
        if (
            not isinstance(rule, dict)
            or set(rule) - {"text", "role", *overrides}
            or not is_icon_glyph(rule.get("text"))
            or not isinstance(rule.get("role"), str)
            or rule["role"] not in colors
        ):
            raise ValueError(f"invalid icons/purposes.toml rule: {purpose}")
        for category, table in overrides.items():
            names = rule.get(category, [])
            origin = f"icons/purposes.toml {purpose}.{category}"
            if not isinstance(names, list):
                raise ValueError(f"{origin} must be a list")
            for name in names:
                _add_icon(
                    table, name, rule["text"], colors[rule["role"]], origin
                )
    return FileIcons(
        dirs=list(overrides["dirs"].values()),
        files=list((files | overrides["files"]).values()),
        exts=list((exts | overrides["exts"]).values()),
        globs=list(overrides["globs"].values()),
    )


def icons_by_basename(file_icons: FileIcons) -> dict[str, FileIcon]:
    """Merge exact names for single-table consumers. Directories win ties."""
    return {
        icon["name"]: icon
        for category in ("files", "dirs")
        for icon in file_icons[category]
    }


class TokenSettings(TypedDict):
    foreground: str
    fontStyle: str


class TokenRule(TypedDict):
    name: str
    scope: str
    settings: TokenSettings


def resolve_token_rules(
    colors: dict[str, str], tokens: object
) -> list[TokenRule]:
    """Resolve roles while preserving rule order and explicit empty styles."""
    if not isinstance(tokens, list):
        raise ValueError("textmate.json syntax rules must be a list")
    rules: list[TokenRule] = []
    for index, token in enumerate(tokens):
        origin = f"textmate.json[{index}]"
        if not isinstance(token, dict):
            raise ValueError(f"{origin} must be an object")
        name = token.get("name")
        role = token.get("role")
        style = token.get("style")
        scopes = token.get("scopes")
        if (
            not isinstance(name, str)
            or not isinstance(role, str)
            or not isinstance(style, str)
        ):
            raise ValueError(f"{origin} requires name, role and style strings")
        if (
            not isinstance(scopes, list)
            or not scopes
            or not all(
                isinstance(scope, str) and scope.strip() for scope in scopes
            )
        ):
            raise ValueError(
                f"{origin} requires a nonempty list of scope strings"
            )
        if role not in colors:
            raise ValueError(f"{origin} unknown syntax color role: {role}")
        rules.append(
            {
                "name": name,
                "scope": ", ".join(scopes),
                "settings": {
                    "foreground": colors[role],
                    "fontStyle": style,
                },
            }
        )
    return rules


def load_dark_theme() -> tuple[Palette, list[TokenRule]]:
    """Load and validate shared dark data without rendering any application."""
    palette = _load_json("palette.json")
    # One level of aliases lets related selections share a base swatch.
    # A literal override always remains independent. Reject chains and cycles
    # through the same RGB validation as unknown roles.
    if isinstance(palette, dict) and isinstance(palette.get("colors"), dict):
        raw = palette["colors"]
        palette["colors"] = {
            role: raw.get(value[1:])
            if isinstance(value, str) and value.startswith("$")
            else value
            for role, value in raw.items()
        }
    if not _is_palette(palette):
        raise ValueError(
            "palette.json requires a colors object with RGB hex values "
            "and a list of exactly 16 ANSI colors"
        )
    for role in palette["colors"]:
        if not re.fullmatch(r"[A-Za-z0-9_-]+", role):
            raise ValueError(
                f"palette.json has an invalid color role: {role!r}"
            )
    tokens = _load_json("textmate.json")
    return palette, resolve_token_rules(palette["colors"], tokens)
