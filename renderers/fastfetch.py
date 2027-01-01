"""Fastfetch color names for section borders and headings."""

import json


def ansi_colors() -> str:
    """Use the terminal palette, including its bright variants."""
    colors = {"keys": "blue"}
    for section, color in {
        "hardware": "cyan",
        "desktop": "green",
        "terminal": "yellow",
        "development": "red",
        "uptime": "magenta",
    }.items():
        colors[section] = color
        colors[section + "_title"] = "bright_" + color
    return (
        json.dumps(
            colors | {"bright_color": False, "title_bold": True}, indent=2
        )
        + "\n"
    )
