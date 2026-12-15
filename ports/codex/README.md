# Codex CLI

The integration targets version `0.163.0`. From this directory, install the TextMate file:

```sh
mkdir -p "${CODEX_HOME:-$HOME/.codex}/themes"
cp iris-nocturne.tmTheme \
  "${CODEX_HOME:-$HOME/.codex}/themes/iris-nocturne.tmTheme"
```

Run `/theme` and select `iris-nocturne` (the file's display name is
`Iris Nocturne`). The picker previews the theme and saves the selection to
`tui.theme` in `$CODEX_HOME/config.toml`. Choose your previous theme through the
same picker to switch back; the custom file can stay.

The theme styles Markdown code blocks and file diffs, as described in the
[Codex documentation](https://learn.chatgpt.com/docs/cli-customization#syntax-highlighting-and-themes).
Other interface colors remain under terminal and CLI control. Use a true-color
terminal for exact HEX colors.

## Updates and removal

Repeat the copy to update and restart the CLI. After switching back you can remove the copied file.
