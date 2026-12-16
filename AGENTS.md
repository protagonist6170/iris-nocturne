# Iris Nocturne repository guide

Use the [documentation index](docs/README.md) for application setup and development guides.

Run builds and tests from the repository root with Python 3.11 or later.

- [Regenerate or check native themes](docs/export.md#tracked-ports) with `--target ports`.
- [Build or check the VS Code package](docs/export.md#build-the-theme) with the default target.
- Run the test suite — `python3 -B -m unittest discover -s tests -p '*_test.py'`

## Directory Structure

- Shared palette, TextMate rules and file icons — `theme/`
- Input validation and native output paths — `generator/`
- Application renderers and VSIX packaging — `renderers/`
- Tracked native themes, runtime sources and application guides — `ports/`
- Shared Ghostty and VS Code background — `assets/backgrounds/`
- Regression tests and fixtures — `tests/`
- Repository workflows and application guides — `docs/`
- Built VSIX and companion files — `dist/vscode/` (ignored by Git)
