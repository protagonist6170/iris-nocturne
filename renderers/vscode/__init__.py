"""Export the VS Code theme, optional gradient and installable extension."""

import json
from pathlib import Path

from generator import PROJECT_ROOT
from generator.source import TokenRule

from . import theme, vsix

VERSION = vsix.VERSION
EXPORT_DIR = "vscode"
_EXTENSION_DIR = Path(__file__).resolve().parent / "extension"
_BACKGROUND = PROJECT_ROOT / "assets/backgrounds/iris-nocturne-dark.png"


def color_theme(
    colors: dict[str, str], ansi: list[str], rules: list[TokenRule]
) -> bytes:
    """Render the standalone native theme."""
    workbench = theme.workbench_colors(colors, ansi)
    return vsix.json_bytes(theme.native_theme(colors, workbench, rules))


def resources(
    colors: dict[str, str], ansi: list[str], rules: list[TokenRule]
) -> dict[str, bytes]:
    """Bundle the same resources in the VSIX and the standalone exports."""
    workbench = theme.workbench_colors(colors, ansi)
    native = vsix.json_bytes(theme.native_theme(colors, workbench, rules))
    stylesheet = theme.stylesheet(
        workbench,
        (_EXTENSION_DIR / "iris-nocturne.css").read_text(encoding="utf-8"),
        _BACKGROUND.read_bytes(),
    )
    appearance = json.loads(
        (_EXTENSION_DIR / "managed-appearance.json").read_text(encoding="utf-8")
    )
    settings = vsix.json_bytes({"workbench.colorTheme": "Iris Nocturne", **appearance})
    return {
        f"{EXPORT_DIR}/iris-nocturne-color-theme.json": native,
        f"{EXPORT_DIR}/iris-nocturne.vsix": vsix.package(
            native, stylesheet, settings, _EXTENSION_DIR
        ),
        f"{EXPORT_DIR}/iris-nocturne.css": stylesheet,
        f"{EXPORT_DIR}/settings.example.json": settings,
    }
