# Iris Nocturne

A dark theme inspired by Xcode 27's Neon Noir. One palette supplies
native colors for editors, terminals and command-line tools. The solid
background is **`#2C255B`**.

[Documentation](docs/README.md) · [Build and install](docs/export.md) · [Development](#development)

## Build the theme

Use **Python 3.11+** from the project root. The generator uses only the
standard library.

```sh
python3 build.py --output-root dist
python3 build.py --output-root dist --check
```

This builds and verifies a local export. The first build in an empty directory
creates 17 home-relative resources and four VS Code files. Git ignores `dist/`.
Install the files you need and activate the theme in each application.

- In **VS Code**, [install](docs/vscode.md#install-the-theme) `dist/vscode/iris-nocturne.vsix`
  (v0.1.18) and select **Iris Nocturne**. The native theme works on its own.
  The [optional gradient](docs/vscode.md#compatibility) modifies the application
  and was validated with official macOS VS Code Stable 1.150.0.
- For **other tools**, find the output file and activation steps in the
  [application table](docs/README.md#application-setup).
- For **existing dotfiles**, [check your mirror](docs/export.md#check-an-existing-mirror)
  without writing. Before replacing Starship or Herdr files,
  [place the block markers](docs/export.md#merging-configuration-blocks) and
  [preview the merge](docs/export.md#preview-a-configuration-mirror).

## Supported applications

Ghostty and VS Code can use the same gradient. Ghostty loads a
[separate PNG](docs/ghostty.md#enable-the-gradient) and VS Code embeds it.
[Neovim](docs/neovim.md#install-the-palette) receives a palette for a local
colorscheme. Yazi, lsd and lazygit share [purpose icons](docs/cli-adapters.md#icon-mapping-and-consumer-limits).

For Git diffs, delta uses [bat's syntax theme](docs/applications.md#bat).
For shell completion, fzf-tab uses the same color argument as fzf. The
[shell setup guide](docs/cli-adapters.md#shell-load-order) explains when
to load each snippet.

## Development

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
