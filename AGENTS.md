# Iris Nocturne repository guide

Use the [documentation index](docs/README.md) for export workflows, application setup and development guides.

Run these commands from the repository root with Python 3.11 or later.

- Build all theme exports — `python3 build.py --output-root dist`
- Check the local exports without writing — `python3 build.py --output-root dist --check`
- Run the test suite — `python3 -B -m unittest discover -s tests -p '*_test.py'`

## Directory Structure

- Shared palette, TextMate rules and file icons — `theme/`
- Input validation, export paths and configuration merges — `generator/`
- Application renderers and the VS Code extension — `renderers/`
- Shared Ghostty and VS Code background — `assets/backgrounds/`
- Regression tests and fixtures — `tests/`
- Repository workflows and application guides — `docs/`
- Generated themes and VSIX package — `dist/` (ignored by Git)
