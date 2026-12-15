# Build and install Iris Nocturne

[Documentation](README.md) · [Application paths](README.md#application-setup) · [Validation](validation.md)

For an existing theme, [choose a port](../README.md#install-a-theme).
The following commands are for maintainers using Python 3.11 or later.

## Tracked ports

```sh
python3 -B build.py --target ports --output-root ports
python3 -B build.py --target ports --output-root ports --check
```

The [path map](../generator/ports.py) pairs native exports with their public
destinations. Only mapped outputs are written. Keep the README, Neovim source
and query files, extension code and licenses beside the generated themes.
This target takes no personal configuration inputs. A stale file is reported,
never removed automatically. Review generated changes with the source edits.

## Releases

The [workflow](../.github/workflows/themes.yml) checks the committed themes
on pushes and pull requests. A pushed version tag matching `v<VERSION>` in
[the VSIX packager](../renderers/vscode/vsix.py) also builds the package,
checks its embedded theme and installation in a fresh profile, then attaches the VSIX
to the GitHub release. Keep the binary out of Git.

## Build the theme

Run these commands from the project root. This legacy layout also builds the VSIX. Use an empty output directory for
the first build. The repository ignores `dist/`.

```sh
python3 build.py --output-root dist
python3 build.py --output-root dist --check
```

The default target, `all`, produces 17 home-relative files and four VS Code
files. `--output-root` is required. The generator renders the selected
resources and validates inputs and merged TOML before writing changed files.
It leaves extra files in place. Repeating the build with the same inputs
should report zero changes.

1. Find your tool in the [application table](README.md#application-setup).
   For home-relative files, install the resources you need from `dist/` into
   the corresponding configuration directories. If you already have Starship
   or Herdr settings, [merge them first](#merging-configuration-blocks).
2. For VS Code, [install the VSIX](../ports/vscode/README.md#install-the-theme) separately.
   For Ghostty, the optional [background PNG](../ports/ghostty/README.md#enable-the-gradient)
   comes from the checkout.
3. Select the theme, reload the affected app or shell and rebuild caches as
   directed by its guide. For example, [bat's cache](applications.md#bat)
   also supplies delta. [Inspect the result](validation.md#visual-review)
   in the actual application.

## Check an existing mirror

This compatibility workflow is optional. It does not produce a complete
Neovim plugin. Use [the standalone port](../ports/neovim/README.md) for that.
Do not use the home export as an installer over a live or symlinked home directory.

Use `--target dotfiles` to build or check 16 files under `.config/`, `.codex/`
and `.claude/`. This target skips the VS Code files and the optional
[RGB filename colors](cli-adapters.md#shared-file-colors) so the shell can
follow the terminal palette. Point at the directory containing these folders,
such as the `home/` directory in a dotfiles repository. The check needs
an existing directory and the system `diff` command.

```sh
python3 build.py --target dotfiles --output-root /path/to/legacy-mirror/home --check
```

`--check` compares each expected file byte for byte, including formatting
and any surrounding settings. It ignores extra files, writes nothing and
cannot tell whether the application has loaded a theme.

| Exit code | `--target dotfiles --check` | Default `--check` |
|---|---|---|
| 0 | All expected files match | All expected files match |
| 1 | Missing or changed files, with unified diffs | Differences or a build error. Read stderr for the paths or error |
| 2 | The comparison could not complete, for example due to invalid TOML or a missing source directory | Invalid command-line arguments |

Argument parsing errors exit with 2 in both modes.

## Merging configuration blocks

The generator replaces one marked region in each existing
`.config/starship.toml` and `.config/herdr/config.toml`. Add the following
markers once per file, flush left on separate lines. Anything between them
will be regenerated.

```toml
# BEGIN GENERATED iris-nocturne
# Colors inside this block are maintained by the generator.
# END GENERATED iris-nocturne
```

Put them after the last setting of a table, immediately before the next
table header or at the end of the file. Keep the [Starship selector](applications.md#starship)
and [Herdr base theme](applications.md#herdr) outside the generated region.
A [fully commented Herdr override](../ports/herdr/README.md#disable-custom-overrides)
stays disabled across builds.

- If a **file is missing**, the export contains a standalone marked block.
  An existing empty file still needs markers.
- If **markers are missing, repeated or out of order**, keep exactly one
  ordered pair. The merged result must parse as TOML.
- If a **following key would change tables**, move the markers past that
  key or before the next table header. The error identifies the affected line.

Text outside the markers keeps its original line endings. New colors use the
line ending of the BEGIN marker. By default both commands read existing
configs from the output directory. Use `--source-root` to read from a
different, existing directory. It supplies only these two configurations.

## Preview a configuration mirror

A mirror might contain the following subset of the exports.

```text
config-repository/
└── home/
    ├── .codex/themes/iris-nocturne.tmTheme
    ├── .claude/themes/iris-nocturne.json
    └── .config/
        ├── ghostty/themes/iris-nocturne
        ├── nvim/lua/iris_nocturne/palette.lua
        ├── yazi/flavors/iris-nocturne.yazi/
        ├── lazygit/themes/iris-nocturne.yml
        ├── fzf/iris-nocturne.sh
        └── zsh/themes/iris-nocturne.zsh
```

Check the [markers](#merging-configuration-blocks) first. Writing to a mirror
linked to your active configuration can immediately change running applications.
Use a fresh preview directory so stale files cannot be copied into the mirror.
The following example uses `rsync` for review and installation. Replace both
paths and run the commands in the same shell.

```sh
theme_project=/path/to/iris-nocturne
config_mirror=/path/to/config-repository/home
theme_export=$(mktemp -d) &&
python3 -B "$theme_project/build.py" --target dotfiles \
  --source-root "$config_mirror" --output-root "$theme_export" &&
python3 -B "$theme_project/build.py" --target dotfiles \
  --source-root "$config_mirror" --output-root "$theme_export" --check &&
rsync -rnic "${theme_export:?}/" "${config_mirror:?}/"
```

Stop if either build command fails. Review the dry run and the merged files
in `$theme_export`. The check above verifies the preview against the source.
It does not compare the preview to what is installed. If the mirror changes
during review, generate a fresh preview.

## Apply the reviewed files

The preview contains only the three home-relative directories. After review,
copy them into the mirror without deleting unrelated files, then check the
mirror itself.

```sh
rsync -rc "${theme_export:?}/" "${config_mirror:?}/" &&
python3 -B "$theme_project/build.py" --target dotfiles \
  --output-root "$config_mirror" --check
```

Deploy the mirror with your usual copies, symlinks or Stow setup. Follow
the [application setup steps](README.md#application-setup) to activate each
resource. Remove the temporary preview when you are done.

When migrating an existing mirror to terminal colors, stop sourcing
`ls-colors/iris-nocturne.sh` before removing its link and file. The build
leaves existing files in place. For older layouts, update the shell reference
to `fzf/iris-nocturne.sh` and check the former `.config/iris-nocturne`
directory for personal files before removing it.
