# File name colors

For fixed RGB colors in lsd, fd and shell completion, copy [iris-nocturne.sh](iris-nocturne.sh)
to `~/.config/ls-colors/`. Add this line **before** completion setup:

```sh
if [ -r "$HOME/.config/ls-colors/iris-nocturne.sh" ]; then
  . "$HOME/.config/ls-colors/iris-nocturne.sh"
fi
```

This replaces `LS_COLORS`. Skip it to keep terminal ANSI colors. Replace
the file to update or remove the source line to disable. Open a fresh shell.
See [file matching](../../docs/cli-adapters.md#shared-file-colors).
