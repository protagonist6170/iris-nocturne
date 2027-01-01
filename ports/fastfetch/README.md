# Fastfetch

[The JSON map](iris-nocturne.json) contains ANSI color names for report
sections. It leaves logo, commands, module order and labels in your config.
The active terminal supplies the RGB values.

Use `keys` as `display.color.keys`. Use each section value in Fastfetch's
color formatting and the corresponding `_title` value in its heading. For
example, the hardware border uses `{#cyan}` and its heading uses
`{#bright_cyan}`. The map can also provide values to a template renderer.

Reapply the map after updating. Restore the previous key and format values
to remove these colors.
