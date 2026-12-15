# Herdr

Copy the [19 color overrides](iris-nocturne.toml) into `~/.config/herdr/config.toml`.
Replace an existing `[theme.custom]` table instead of defining it twice.
To update, replace just the marked section and reload the running server
with `herdr server reload-config`. Keep the built-in base theme and behavioral settings
in your configuration. For example, use `name = "catppuccin"` under `[theme]` as
the base; `iris-nocturne` is not a built-in Herdr theme name.

The sidebar inherits the terminal background through `sidebar_bg = "reset"`.
Active rows, selections, menus, and other panels keep distinct backgrounds.

Herdr and Claude Code use the shared terminal surface roles, which complement
the terminal gradient. Neovim, fzf, lazygit, Yazi, and btop also use these roles
for selected rows, panels, or tabs. Delta uses `terminal_surface` and two
additional colors for its blame groups.

| Herdr token | Role and use |
|---|---|
| `panel_bg` | `terminal_float` (`#3B3664`) for menus and popups |
| `active_row_bg` | `terminal_raised` (`#413E7A`): active row |
| `surface_dim` | `terminal_surface` (`#36325D`): matches Claude Code message surfaces |
| `surface0` | `terminal_raised` (`#413E7A`): local control emphasis |
| `selection_bg` | `terminal_selection` (`#49487B`): keyboard navigation selection |
| `surface1` | `terminal_border` (`#6E6A92`): stronger surface layer |
| `overlay0` | `comment` (`#ADB4CE`): secondary labels and separators |

Field definitions follow the [Herdr v0.9.5 source](https://github.com/herdrdev/herdr/blob/v0.9.5/src/app/state.rs).

### Disable custom overrides

Selecting a built-in theme in Herdr leaves custom overrides in place. To return
to the built-in palette, keep the generated block markers and comment out the
entire `[theme.custom]` table, including every color key. Keep every key commented when updating a disabled block by hand.

Remove the leading `# ` from each line in the block to re-enable it. A commented
table header with uncommented keys can change which TOML
table owns those keys.

## Updates and removal

Reload after changing the overrides. Restore any previous custom table when removing Iris.
