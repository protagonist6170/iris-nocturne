"""Render the claude theme format from shared colors."""

import json


def claude_theme(colors: dict[str, str], ansi: list[str]) -> str:
    """Override documented Claude Code UI tokens on the built-in dark base."""
    roles = {
        "claude": "accent",
        "permission": "accent",
        "text": "foreground",
        "inverseText": "background",
        "inactive": "muted",
        "subtle": "comment",
        "suggestion": "member",
        "ide": "member",
        "briefLabelYou": "member",
        "remember": "keyword",
        "merged": "keyword",
        "effortUltra": "keyword",
        "success": "added",
        "autoAccept": "added",
        "error": "error",
        "warning": "warning",
        "bashBorder": "keyword",
        "promptBorder": "terminal_border",
        "planMode": "preprocessor",
        "fastMode": "string",
        "diffAdded": "terminal_diff_add",
        "diffRemoved": "terminal_diff_delete",
        "diffAddedWord": "terminal_diff_add_emphasis",
        "diffRemovedWord": "terminal_diff_delete_emphasis",
        "diffAddedDimmed": "terminal_surface",
        "diffRemovedDimmed": "terminal_surface",
        "userMessageBackground": "terminal_message_bg",
        "bashMessageBackgroundColor": "terminal_message_bg",
        "memoryBackgroundColor": "terminal_message_bg",
        "composerSidebarBackground": "terminal_message_bg",
        "userMessageBackgroundHover": "terminal_message_hover",
        "selectionBg": "terminal_selection",
        "rate_limit_fill": "accent",
        "rate_limit_empty": "terminal_surface",
        "briefLabelClaude": "accent",
        "claudeShimmer": "keyword",
        "permissionShimmer": "keyword",
        "promptBorderShimmer": "keyword",
        "fastModeShimmer": "keyword",
        "inactiveShimmer": "foreground",
    }
    overrides = {token: colors[role] for token, role in roles.items()}
    overrides["warningShimmer"] = ansi[11]  # ANSI bright yellow.
    return (
        json.dumps(
            {
                "name": "Iris Nocturne",
                "base": "dark",
                "overrides": overrides,
            },
            indent=2,
        )
        + "\n"
    )
