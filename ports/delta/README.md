# delta

[Install bat's theme and rebuild its cache](../bat/README.md) first. Then include
[iris-nocturne.gitconfig](iris-nocturne.gitconfig) from your Git configuration and set
`delta.features` to `iris-nocturne`. Resolve the include path relative to your
actual Git configuration layout.

Context lines and hunk headers inherit the background. Added and deleted lines
use the terminal diff colors, with bold word emphasis. Grep uses a violet range
fill and a separate match color. Blame groups whole lines by commit using
`#36325D`, `#3C3C69`, and `#453865`. The colors repeat when more than three
commits are displayed. Keep paging and feature selection in your Git config.

## Updates and removal

To update, replace the included file and update bat. To disable, restore your previous features and remove the Iris include.
