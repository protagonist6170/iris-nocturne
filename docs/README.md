# Iris Nocturne documentation

[Project overview](../README.md) · [Application setup](#application-setup) · [Development](#development)

## Application setup

[Choose an application](../README.md#install-a-theme) to use its checked-in
theme directly. The [shell guide](cli-adapters.md#shell-load-order) covers
cross-tool ordering. See [VS Code recovery](../ports/vscode/README.md#disable-or-restore)
before uninstalling a managed background.

## Workflows

- [Regenerate checked-in themes](export.md#tracked-ports) or [build a VSIX](export.md#build-the-theme).
- [Validate the exports](validation.md) and [inspect syntax roles](syntax.md).
- [Compare a legacy home mirror](export.md#check-an-existing-mirror) or
  [merge marked TOML blocks](export.md#merging-configuration-blocks).

## Development

| Change | Implementation and checks |
|---|---|
| Change a color or syntax category | [Palette](../theme/palette.json) · [Ordered TextMate rules](../theme/textmate.json) · [Color roles](syntax.md#color-roles) |
| Add a shared icon or case-sensitive filename | [Icon rules and consumer limits](cli-adapters.md#icon-mapping-and-consumer-limits) · [lazygit checks](validation.md#lazygit-integration) |
| Load and validate shared inputs | [Source loader](../generator/source.py) · [Architecture decision](adr/0001-theme-generation.md) |
| Add an application | [Steps below](#add-an-application) · [Renderers](../renderers/) · [Export paths](../generator/exports.py) |
| Change a merge or CLI option | [Managed TOML blocks](../generator/managed_blocks.py) · [Build command](../build.py) · [Export checks](validation.md#export-consistency) |
| Check a Neovim integration | [Semantic roles and queries](../ports/neovim/README.md#semantic-roles-and-queries) · [Isolated checks](validation.md#neovim-integration) |
| Change the VS Code theme or extension | [Workbench colors and CSS](../renderers/vscode/theme.py) · [Runtime and templates](../ports/vscode/extension/) · [VSIX packager](../renderers/vscode/vsix.py) · [Extension checks](vscode-validation.md) |

### Add an application

1. Identify the native format and supported styles. Reuse an existing
   renderer for shared formats. bat, Yazi and Codex CLI share identical
   TextMate XML, and delta consumes it through bat.
2. Implement new mappings under [renderers/](../renderers/). Keep native
   configuration and activation instructions in the application guide.
3. Register the native export in [exports.py](../generator/exports.py) and its tracked destination in [ports.py](../generator/ports.py)
   and validate the resource before returning it to the build command.
4. Test the important mappings, format constraints or consumer behavior.
   [Run the suite](validation.md#python-test-suite) and
   [compare a fresh export](validation.md#export-consistency).
5. Update the [application table](../README.md#install-a-theme) and add a port README.
   Document changes in classification support in the [syntax guide](syntax.md).
