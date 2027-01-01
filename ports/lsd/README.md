# lsd

Copy [colors.yaml](colors.yaml) and [icons.yaml](icons.yaml) to
`~/.config/lsd/` or `$XDG_CONFIG_HOME/lsd/`. Back up any existing overrides.
In `config.yaml` set these keys in the corresponding sections:

```yaml
color:
  when: auto
  theme: custom
icons:
  theme: fancy
```

Use a Nerd Font for the icons. File names use your terminal's `LS_COLORS`
or the [separate ANSI or RGB table](../ls-colors/README.md). Replace the two
files to update. Restore the original files and keys to switch back.
