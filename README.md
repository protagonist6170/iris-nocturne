# Iris Nocturne

A dark theme inspired by Xcode 27's Neon Noir. One palette supplies
native colors for editors, terminals and command-line tools. The solid
background is **`#2C255B`**.

[Documentation](docs/README.md) · [Build and install](docs/export.md) · [Development](#development)

## Install a theme

Choose an application below. Each directory contains its own instructions,
including how to update or switch back. Text themes are ready to use from
this checkout. No Python build, personal dotfiles or global installer is required.

| Application | What to use |
|---|---|
| [Ghostty](ports/ghostty/) | Native color file and instructions for the existing [gradient](ports/ghostty/#enable-the-gradient) |
| [Neovim](ports/neovim/) | Complete Lua colorscheme, plugin highlights and Tree-sitter queries |
| [VS Code](ports/vscode/) | Install the VSIX from [Releases](https://github.com/protagonist6170/iris-nocturne/releases). The existing optional gradient requires official macOS Stable. |
| [bat](ports/bat/) · [delta](ports/delta/) | TextMate syntax theme and Git diff feature |
| [Lazygit](ports/lazygit/) | Mergeable YAML overlay |
| [Yazi](ports/yazi/) · [lsd](ports/lsd/) | File colors and icons |
| [btop](ports/btop/) | Native monitor theme |
| [Fastfetch](ports/fastfetch/) | ANSI color names for report sections |
| [Starship](ports/starship/) | TOML palette for your existing prompt |
| [Zsh](ports/zsh/) · [fzf](ports/fzf/) · [LS_COLORS](ports/ls-colors/) | Individual shell scripts and [load order](docs/cli-adapters.md#shell-load-order) |
| [Codex CLI](ports/codex/) · [Claude Code](ports/claude-code/) | Themes for the built-in pickers |

Neovim and Yazi use the application subdirectory. Follow their instructions
for local runtime paths and manual installation. Ghostty and VS Code both
default to a solid background. Keep fonts, layout and key bindings in your
personal configuration.

## Development

Use Python 3.11+ from the repository root. Edit [shared inputs](theme/)
and the relevant renderer, then regenerate and check the tracked themes.

```sh
python3 -B build.py --target ports --output-root ports
python3 -B build.py --target ports --output-root ports --check
```

See [exports and releases](docs/export.md) for native themes and the VSIX.

Run the test suite from the project root after changing the theme or generator.

```sh
python3 -B -m unittest discover -s tests -p '*_test.py'
```

Check [tool requirements and skips](docs/validation.md#python-test-suite).
Neovim highlight checks and the installed VS Code scenarios run separately.
The [development index](docs/README.md#development) links each task to its
source files, tests and integration guides.

## Design and provenance

Foreground, comment, keyword, string, number, and preprocessor colors were
recorded from Xcode 27.1's built-in Neon Noir dark preset, resolved by Xcode, and
rounded to 8-bit sRGB. Backgrounds, interface colors, diagnostics, and terminal
ANSI colors are adaptations.

Identifier categories draw on Catppuccin Mocha. Functions and Zsh commands share
soft iris blue (`#8F9FFF`). Type declarations and references share cyan
(`#4DC5FD`). Named constants and enum members use blue (`#299ED9`) at both
declarations and references. See the
[syntax guide](docs/syntax.md) for mappings and parser limitations, and
[`theme/palette.json`](theme/palette.json) for source notes.

This is an independent adaptation. No Apple theme files or application binaries
are distributed.

## License

- [MIT](LICENSE): the theme and generator.
- [Catppuccin MIT](licenses/catppuccin-LICENSE): adapted Yazi file-type rules and styles.
- [Yazi MIT](licenses/yazi-LICENSE): filename and extension icon mappings. Glyphs
  are supplied by the user's Nerd Font.
- [lsd Apache-2.0](licenses/lsd-LICENSE): adapted built-in icon keys from the pinned version.
