# File name colors

Choose [ANSI](iris-nocturne-ansi.sh) to follow the terminal palette or
[RGB](iris-nocturne.sh) for fixed Iris colors. Both files set `LS_COLORS`
using the same file types and extensions. Copy the chosen file into
`~/.config/ls-colors/` and source it before completion and file listing tools.

For Zsh, the ANSI setup looks like this. Substitute `iris-nocturne.sh` for RGB.

```zsh
source "$HOME/.config/ls-colors/iris-nocturne-ansi.sh"
zstyle ':completion:*' list-colors "${(@s.:.)LS_COLORS}"
```

Replace the file to update. Remove the source and style lines to disable
and start a fresh shell. See [file matching](../../docs/cli-adapters.md#shared-file-colors).
