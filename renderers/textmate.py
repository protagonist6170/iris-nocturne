"""Render the textmate theme format from shared colors."""

import plistlib

from generator.source import TokenRule


def textmate_theme(
    colors: dict[str, str], rules: list[TokenRule]
) -> bytes:
    """Serialize shared syntax rules with the TextMate default colors."""
    defaults = {
        "background": colors["background"],
        "foreground": colors["foreground"],
        "caret": colors["accent"],
        "selection": colors["terminal_raised"],
        "selectionForeground": colors["foreground"],
        "lineHighlight": colors["editor_current_line"],
        "invisibles": colors["subtle"],
        "gutter": colors["background"],
        "gutterForeground": colors["subtle"],
        "findHighlight": colors["terminal_find_current"],
        "findHighlightForeground": colors["terminal_find_current_text"],
    }
    settings = [{"settings": defaults}, *rules]
    return plistlib.dumps(
        {
            "name": "Iris Nocturne",
            "author": "Protagonist",
            "settings": settings,
        },
        sort_keys=False,
    )

