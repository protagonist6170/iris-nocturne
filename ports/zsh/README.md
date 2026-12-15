# Zsh

Copy [iris-nocturne.zsh](iris-nocturne.zsh) to `~/.config/zsh/themes/`.
Source it **after** loading zsh-autosuggestions and fast-syntax-highlighting:

```zsh
[[ ! -r "$HOME/.config/zsh/themes/iris-nocturne.zsh" ]] ||
  source "$HOME/.config/zsh/themes/iris-nocturne.zsh"
```

The script styles installed plugins. It does not install plugins or change
key bindings. Replace the file to update or remove the source line to
disable, then start a new Zsh session. See [shell load order](../../docs/cli-adapters.md#shell-load-order).
