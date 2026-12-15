# fzf and fzf-tab

Copy [iris-nocturne.sh](iris-nocturne.sh) to `~/.config/fzf/`. Before
initializing fzf, append its color argument once to your existing flags:

```sh
if [ -r "$HOME/.config/fzf/iris-nocturne.sh" ]; then
  . "$HOME/.config/fzf/iris-nocturne.sh"
  case " ${FZF_DEFAULT_OPTS-} " in
    *" $IRIS_NOCTURNE_FZF_COLORS "*) ;;
    *) export FZF_DEFAULT_OPTS="${FZF_DEFAULT_OPTS:+$FZF_DEFAULT_OPTS }$IRIS_NOCTURNE_FZF_COLORS" ;;
  esac
fi
```

For Zsh completion, also pass the same argument to [fzf-tab](../../docs/cli-adapters.md#fzf-and-fzf-tab).
To update, replace the file. Remove the snippet and any fzf-tab reference to
disable. Start a fresh shell after changes.
