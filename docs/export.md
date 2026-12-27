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
