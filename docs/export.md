# Build and install Iris Nocturne

[Documentation](README.md) · [Application paths](README.md#application-setup) · [Validation](validation.md)

For an existing theme, [choose a port](../README.md#install-a-theme).
The following commands are for maintainers using Python 3.11 or later.

## Tracked ports

```sh
python3 -B build.py --target ports --output-root ports
python3 -B build.py --target ports --output-root ports --check
```

The [generator](../generator/ports.py) writes the native files in place. Keep the README, Neovim source
and query files, extension code and licenses beside the generated themes.
This target takes no personal configuration inputs. A stale file is reported,
never removed automatically. Review generated changes with the source edits.

### Resource manifest

[ports/manifest.json](../ports/manifest.json) describes resources available
from a full checkout. In schema 1, `files` maps stable keys to paths relative
to the repository root. Each entry in `trees` lists a relative `root` and
individual files relative to that directory. Copy only the listed files.
The consumer chooses the applications, local destinations and settings.
A fresh output directory contains generated files only. The checkout also
provides the hand-written runtime, queries, licenses and background.

Declare new resources in [manifest.py](../generator/manifest.py) and rerun
the tracked ports build. The build rejects missing resources, unlisted
outputs and omissions in the Neovim and Yazi runtime lists. Before copying
or removing installed files, consumers can run the read-only `--check`
command above in a trusted checkout to verify the manifest and tracked
exports. Review schema changes with consumers before release.

### Shared colors

In [palette.json](../theme/palette.json), a color can refer to a literal RGB
role with a single `$` prefix. For example, `$terminal_raised` keeps completion
and terminal selection surfaces in sync. Use an RGB value to tune a surface
independently. The loader rejects unknown names, chained aliases and cycles.
Renderers and native applications always receive resolved colors.

## Releases

The [workflow](../.github/workflows/themes.yml) checks the committed themes
on pushes and pull requests. A pushed version tag matching `v<VERSION>` in
[the VSIX packager](../renderers/vscode/vsix.py) also builds the package,
checks its embedded theme and installation in a fresh profile, then attaches the VSIX
to the GitHub release. Keep the binary out of Git.

## Build the theme

The default target builds the VS Code extension and its companion files.
Use a fresh output directory for packaging.

```sh
python3 -B build.py --output-root dist
python3 -B build.py --output-root dist --check
```

Install `dist/vscode/iris-nocturne.vsix` using the [VS Code guide](../ports/vscode/README.md).
The other files in `dist/vscode/` are the color theme, CSS, local background
PNG and example settings. The CSS resolves the PNG relative to its own folder.
The check returns 0 for a match and 1 on drift or a build error. It never writes files.
Unrelated files left by previous builds are ignored. Install other applications' native
themes directly from [ports](../ports/).
