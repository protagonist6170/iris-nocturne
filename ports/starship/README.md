# Starship

Copy [the palette table](iris-nocturne.toml) to the end of your `starship.toml`.
To update, replace the `[palettes.iris-nocturne]` table. Select it at the top of the file,
before any table header:

```toml
palette = "iris-nocturne"
```

Keep your prompt layout, modules, and other palettes unchanged. Set the Git status module's modified style to `changed` and its
untracked style to `warning` to match the file tools. The `teal` alias uses
`hint`.

The prompt roles include `prompt_success`, `prompt_error`, `directory`,
`branch`, `commit` and language names. For example, use
`style = "bold directory"` under `[directory]`. The renderer maps these names
to semantic or ANSI colors. A separate layout template can be combined with
the palette at install time. Keep the palette selector in the layout and
append the complete table once.

For automated composition, [styles.json](styles.json) maps each prompt slot
to a complete Starship style, including emphasis and Git status colors.
Use a slot such as `directory` or `modified` in your layout and look up its
value when rendering. Install the palette and styles from the same checkout.

## Updates and removal

To switch back, select your previous palette and reload the prompt. If your prompt uses `added`, `changed`, `deleted`, `error`, `hint`, `muted` or `warning`, define those names in the replacement palette or switch the corresponding styles to standard color names.
