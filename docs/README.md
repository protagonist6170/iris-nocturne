# Iris Nocturne documentation

[Project overview](../README.md) · [Application setup](#application-setup) · [Development](#development)

## Workflows

| Task | Start here |
|---|---|
| Build and install a theme from this checkout | [Build the theme](export.md#build-the-theme), then choose an [application](#application-setup) |
| Install a VSIX you already have | [Select the native theme](vscode.md#install-the-theme) · [Check gradient compatibility](vscode.md#compatibility) |
| Find differences without writing to a dotfiles mirror | [Check an existing mirror](export.md#check-an-existing-mirror) |
| Update Starship and Herdr without losing personal settings | [Place the markers](export.md#merging-configuration-blocks), [preview the merge](export.md#preview-a-configuration-mirror), then [apply reviewed files](export.md#apply-the-reviewed-files) |
| Load file colors, completion, fzf and Zsh plugins together | [Shell load order](cli-adapters.md#shell-load-order) |
| Migrate or undo a VS Code background | [Migrate legacy CSS](vscode.md#migrate-an-existing-css-loader-installation) · [Disable or restore](vscode.md#disable-or-restore) · [Recover after updates](vscode.md#updates-and-recovery) |
| Explain why the same code has different colors | [Classification and fallbacks](syntax.md#classification-and-fallbacks) · [Grammar limits](syntax.md#grammar-specific-limits) |
| Verify a change | [Run the suite](validation.md#python-test-suite) · [Compare exports](validation.md#export-consistency) · [Inspect the result](validation.md#visual-review) |

## Application setup

Paths are relative to `--output-root`. The full build includes 17 home-relative
files and four VS Code files. The `dotfiles` target leaves filename colors to
the shell and skips the VS Code files.

| Tool | Generated resource | Setup and activation |
|---|---|---|
| Ghostty | `.config/ghostty/themes/iris-nocturne` | [Select the theme](ghostty.md#install-the-theme) · [Optional background PNG](ghostty.md#enable-the-gradient) |
| Neovim | `.config/nvim/lua/iris_nocturne/palette.lua` | [Load the palette](neovim.md#install-the-palette) · [Local modules and queries](neovim.md#module-layout) |
| bat | `.config/bat/themes/iris-nocturne.tmTheme` | [Rebuild the cache and select the theme](applications.md#bat) |
| delta | `.config/git/themes/iris-nocturne.gitconfig` | [Use bat syntax and enable the Git feature](applications.md#delta) |
| lazygit | `.config/lazygit/themes/iris-nocturne.yml` | [Load the overlay](lazygit.md#install-the-overlay) · [Neovim and Snacks](lazygit.md#neovim-and-snacks) · [delta and rawGit](lazygit.md#diffs-and-restoration) |
| Yazi | `.config/yazi/flavors/iris-nocturne.yazi/flavor.toml` and `.config/yazi/flavors/iris-nocturne.yazi/tmtheme.xml` | [Select the flavor](applications.md#yazi) · [Statusline styles](applications.md#flavor-styles-and-statusline-api) |
| btop | `.config/btop/themes/iris-nocturne.theme` | [Set colors and transparency](applications.md#btop) |
| Starship | `.config/starship.toml` | [Select the generated prompt palette](applications.md#starship) |
| Herdr | `.config/herdr/config.toml` | [Use a base theme](applications.md#herdr) · [Disable custom overrides](applications.md#disable-custom-overrides) |
| Codex CLI | `.codex/themes/iris-nocturne.tmTheme` | [Choose syntax colors](applications.md#codex-cli) |
| Claude Code CLI | `.claude/themes/iris-nocturne.json` | [Choose interface colors](applications.md#claude-code-cli) |
| lsd | `.config/lsd/colors.yaml` and `.config/lsd/icons.yaml` | [Enable custom metadata and icons](cli-adapters.md#lsd-configuration) |
| lsd, fd and file completion | `.config/ls-colors/iris-nocturne.sh` (`all` only) | [Load filename colors before completion](cli-adapters.md#shared-file-colors) |
| fzf and fzf-tab | `.config/fzf/iris-nocturne.sh` | [Append one color argument](cli-adapters.md#fzf-and-fzf-tab) |
| Zsh | `.config/zsh/themes/iris-nocturne.zsh` | [Load highlighting and autosuggestions](cli-adapters.md#zsh-highlighting-and-autosuggestions) |
| VS Code | `vscode/iris-nocturne.vsix` | [Install the extension](vscode.md#install-the-theme) · [Enable the optional gradient](vscode.md#enable-the-gradient) |
| VS Code inspection files | `vscode/iris-nocturne-color-theme.json`, `vscode/iris-nocturne.css` and `vscode/settings.example.json` | [Package contents](vscode.md#package-and-development). Only the VSIX needs installation. |

## Development

| Change | Implementation and checks |
|---|---|
| Change a color or syntax category | [Palette](../theme/palette.json) · [Ordered TextMate rules](../theme/textmate.json) · [Color roles](syntax.md#color-roles) |
| Add a shared icon or case-sensitive filename | [Icon rules and consumer limits](cli-adapters.md#icon-mapping-and-consumer-limits) · [lazygit checks](validation.md#lazygit-integration) |
| Load and validate shared inputs | [Source loader](../generator/source.py) · [Architecture decision](adr/0001-theme-generation.md) |
| Add an application | [Steps below](#add-an-application) · [Renderers](../renderers/) · [Export paths](../generator/exports.py) |
| Change a merge or CLI option | [Managed TOML blocks](../generator/managed_blocks.py) · [Build command](../build.py) · [Export checks](validation.md#export-consistency) |
| Check a Neovim integration | [Semantic roles and queries](neovim.md#semantic-roles-and-queries) · [Isolated checks](validation.md#neovim-integration) |
| Change the VS Code theme or extension | [Workbench colors and CSS](../renderers/vscode/theme.py) · [Runtime and templates](../renderers/vscode/extension/) · [VSIX packager](../renderers/vscode/vsix.py) · [Extension checks](vscode-validation.md) |

### Add an application

1. Identify the native format and supported styles. Reuse an existing
   renderer for shared formats. bat, Yazi and Codex CLI share identical
   TextMate XML, and delta consumes it through bat.
2. Implement new mappings under [renderers/](../renderers/). Keep native
   configuration and activation instructions in the application guide.
3. Register the output path in [generator/exports.py](../generator/exports.py)
   and validate the resource before returning it to the build command.
4. Test the important mappings, format constraints or consumer behavior.
   [Run the suite](validation.md#python-test-suite) and
   [compare a fresh export](validation.md#export-consistency).
5. Update the [application table](#application-setup) and setup guide.
   Document changes in classification support in the [syntax guide](syntax.md).
