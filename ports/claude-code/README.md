# Claude Code CLI

The theme format targets version `2.1.304`; message background fields target
`2.1.306`. From this directory, install the native JSON file:

```sh
mkdir -p ~/.claude/themes
cp iris-nocturne.json \
  ~/.claude/themes/iris-nocturne.json
```

If `~/.claude/themes` did not exist when Claude Code started, restart once after
installation. Run `/theme` and choose `Iris Nocturne`; the saved ID is
`custom:iris-nocturne`. Subsequent file edits reload automatically. Use `/theme`
to switch back to your previous theme.

The JSON inherits `base: "dark"` and overrides 41 official tokens:

| Claude Code token | Palette mapping |
|---|---|
| `claude`, `permission`, `briefLabelClaude`, `rate_limit_fill` | `accent` |
| `text`, `inactiveShimmer` | `foreground` |
| `inverseText` | `background`: text on colored badges |
| `diffAddedDimmed`, `diffRemovedDimmed` | `terminal_surface` (`#36325D`) |
| `inactive`, `subtle` | `muted`, `comment` (`#ADB4CE`), respectively |
| `suggestion`, `ide`, `briefLabelYou` | `member` |
| `remember`, `merged`, `effortUltra` | `keyword` |
| `success`, `autoAccept` | `added` |
| `error` | `error` |
| `warning` | `warning` |
| `bashBorder` | `keyword` |
| `promptBorder` | `terminal_border` (`#6E6A92`) |
| `rate_limit_empty` | `terminal_surface` |
| `planMode`, `fastMode` | `preprocessor`, `string`, respectively |
| `diffAdded`, `diffRemoved` | `terminal_diff_add`, `terminal_diff_delete`, respectively |
| `diffAddedWord`, `diffRemovedWord` | `terminal_diff_add_emphasis`, `terminal_diff_delete_emphasis`, respectively |
| `userMessageBackground`, `bashMessageBackgroundColor`, `memoryBackgroundColor`, `composerSidebarBackground` | `terminal_surface` (`#36325D`) |
| `userMessageBackgroundHover`, `selectionBg` | `terminal_surface_hover` (`#433E6D`), `terminal_selection` (`#49487B`), respectively |
| `claudeShimmer`, `permissionShimmer`, `promptBorderShimmer`, `fastModeShimmer` | `keyword` |
| `warningShimmer` | ANSI bright yellow (`ansi[11]`) |

Unspecified tokens inherit from `dark`. Some backgrounds and selections appear
only in fullscreen mode. This export uses UI tokens, not TextMate syntax scopes;
see the [Claude Code documentation](https://code.claude.com/docs/en/terminal-config#create-a-custom-theme)
for the format and loading behavior.

## Updates and removal

Repeat the copy to update. After switching back you can remove the copied file.
