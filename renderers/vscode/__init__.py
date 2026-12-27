"""Export the VS Code theme, optional gradient and installable extension."""

import json

from generator import PROJECT_ROOT
from generator.source import TokenRule

from . import theme
from . import vsix

VERSION = vsix.VERSION
EXPORT_DIR = "vscode"
_EXTENSION_DIR = PROJECT_ROOT / "ports/vscode/extension"
_BACKGROUND = PROJECT_ROOT / "assets/backgrounds/iris-nocturne-dark.png"


def color_theme(
    colors: dict[str, str], ansi: list[str], rules: list[TokenRule]
) -> bytes:
    """Render the standalone native theme."""
    workbench = theme.workbench_colors(colors, ansi)
    return vsix.json_bytes(theme.native_theme(colors, workbench, rules))


def _example_settings(raw: bytes) -> bytes:
    """Limit managed settings to the custom title bar and Iris canvas."""
    try:
        appearance: object = json.loads(raw.decode("utf-8"))
    except ValueError as error:
        raise ValueError(f"managed-appearance.json: {error}") from error
    fields = {"window.titleBarStyle", "workbench.colorCustomizations"}
    if (
        not isinstance(appearance, dict)
        or set(appearance) != fields
        or appearance["window.titleBarStyle"] != "custom"
    ):
        raise ValueError("invalid managed-appearance.json settings")
    scopes = appearance["workbench.colorCustomizations"]
    if not isinstance(scopes, dict) or set(scopes) != {"[Iris Nocturne]"}:
        raise ValueError("managed-appearance.json must scope colors to Iris")
    colors = scopes["[Iris Nocturne]"]
    canvas_keys = {
        "terminal.background",
        "terminalStickyScroll.background",
        "terminalStickyScrollHover.background",
        "minimap.background",
        "editorGutter.background",
        "notebook.cellEditorBackground",
        "notebook.outputContainerBackgroundColor",
    }
    if not isinstance(colors, dict):
        raise ValueError("managed-appearance.json requires an Iris color map")
    if changed := canvas_keys.symmetric_difference(colors):
        raise ValueError(
            "managed-appearance.json has missing or unexpected canvas keys: "
            + ", ".join(sorted(changed))
        )
    if any(color != "#00000000" for color in colors.values()):
        raise ValueError("managed-appearance.json requires transparent colors")
    return vsix.json_bytes(
        {"workbench.colorTheme": "Iris Nocturne", **appearance}
    )


def resources(
    colors: dict[str, str], ansi: list[str], rules: list[TokenRule]
) -> dict[str, bytes]:
    """Bundle the same resources in the VSIX and the standalone exports."""
    workbench = theme.workbench_colors(colors, ansi)
    native = vsix.json_bytes(theme.native_theme(colors, workbench, rules))
    image = _BACKGROUND.read_bytes()
    stylesheet = theme.stylesheet(
        workbench,
        (_EXTENSION_DIR / "iris-nocturne.css").read_text(encoding="utf-8"),
        image,
    )
    appearance = (_EXTENSION_DIR / "managed-appearance.json").read_bytes()
    settings = _example_settings(appearance)
    return {
        f"{EXPORT_DIR}/iris-nocturne-color-theme.json": native,
        f"{EXPORT_DIR}/iris-nocturne.vsix": vsix.package(
            native,
            stylesheet,
            settings,
            _EXTENSION_DIR,
            image=image,
            appearance=appearance,
        ),
        f"{EXPORT_DIR}/iris-nocturne.css": stylesheet,
        f"{EXPORT_DIR}/{_BACKGROUND.name}": image,
        f"{EXPORT_DIR}/settings.example.json": settings,
    }
