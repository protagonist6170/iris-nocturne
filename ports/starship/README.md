# Starship

Copy [the palette table](iris-nocturne.toml) to the end of your `starship.toml`.
To update, replace the marked block once. Select it at the top of the file,
before any table header:

```toml
palette = "iris-nocturne"
```

Keep your prompt layout, modules, and other palettes unchanged. Set the Git status module's modified style to `changed` and its
untracked style to `warning` to match the file tools. The `teal` alias uses
`hint` in both Starship and Herdr. See the [managed-block workflow](../../docs/export.md#merging-configuration-blocks).

## Updates and removal

To switch back, select your previous palette and reload the prompt. If your prompt uses `added`, `changed`, `deleted`, `error`, `hint`, `muted` or `warning`, define those names in the replacement palette or switch the corresponding styles to standard color names.
