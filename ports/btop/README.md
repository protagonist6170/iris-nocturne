# btop

Install [iris-nocturne.theme](iris-nocturne.theme) under `themes/` in the btop
configuration directory and select `color_theme = "iris-nocturne"`. Keep panel
layout, transparency, and save-on-exit settings in your btop config. Meters
use `terminal_surface` (`#36325D`), and selected or followed process rows use
`terminal_raised` (`#2F3768`). Set `theme_background = false` in btop's config
to let its main area inherit the terminal background.

Panel borders have their own colors. CPU uses `#7982BF`, memory `#7794BE`,
network `#65A7A8` and processes `#977EC3`. Internal dividers use
`terminal_panel_border` (`#595880`), shared with inactive Lazygit borders.
Graphs and meters keep their metric colors.

## Updates and removal

Replace the theme file to update. Select `Default` or your previous theme before removing it.
