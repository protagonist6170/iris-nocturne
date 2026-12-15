# Validate Iris Nocturne

[Documentation](README.md) · [Export workflow](export.md) · [Visual review](#visual-review)

Run the suite and compare a fresh export from the repository root. The suite
uses installed tools and temporary resources. It installs no dependencies
and deploys no themes. The [Neovim mapping checks](#neovim-integration)
and [installed VS Code scenarios](vscode-validation.md#prepare-an-isolated-application)
require separate environments and manual setup.

## Python test suite

Run the following command with Python 3.11 or later. The Python code uses
only the standard library.

```sh
python3 -B -m unittest discover -s tests -p '*_test.py' -v
```

| Test file | Coverage |
|---|---|
| `theme_source_test.py` | Color values, ANSI palette, and syntax input validation |
| `syntax_test.py` | TextMate rule order, category-to-palette roles using distinct test colors, and explicit empty font styles |
| `build_test.py` | CLI usage outside the checkout, output checks, shared XML, cross-application mappings, TOML parsing and configuration preservation |
| `managed_blocks_test.py` | Missing and empty files, TOML table scope and disabled Herdr overrides |
| `vscode/theme_test.py` | Reproducible VSIX and local runtime, 256-pixel PNG icon and manifest parity, bundled-resource and canonical README parity, background transactions, recovery and extension lifecycle, settings limited to Iris, shared syntax/semantics, ANSI, opaque native fallback, and native/CSS floating-surface agreement |
| `textmate_integration_test.py` | Actual Python, Markdown, JSON, YAML, and TOML syntax categories against palette roles in an isolated bat cache |
| `cli_adapters_test.py` | delta blame backgrounds, lsd/fd attribute precedence and icons, fzf option preservation, Zsh styles, and invalid-input failure before writes |
| `lazygit/theme_test.py` | Palette, shared icons and aliases, invalid-input failure before writes, native PTY/delta rendering, and isolated Snacks parent editing |

Invalid-input checks run the build command with temporary theme data or
filename rules. The Zsh check reads actual shell state for Python assertions. The
lsd/fd fixture writes only the exports those consumers use.

Integration coverage depends on tools available through `PATH`:

| Dependency | Behavior when unavailable |
|---|---|
| Node.js | Skip background transaction/recovery checks; native theme and package checks still run |
| bat | Skip actual TextMate color checks |
| delta | Skip the standalone blame-rendering check |
| lsd and zsh | Skip file-state and icon integration checks if either is missing |
| fd | Omit fd checks within the file-tool test; the rest of that test still runs |
| fzf and zsh | Skip fzf option integration checks if either is missing |
| zsh | Skip the standalone Zsh style-loading check |
| lazygit, git, bat, delta, and a POSIX PTY | Skip native lazygit/delta checks when tools are unavailable; PTY access is required when running them |
| Neovim and an installed Snacks runtime | Skip Snacks checks if unavailable; set `IRIS_SNACKS_PATH` for a nonstandard plugin location |

Read the skip messages: a passing suite does not verify unavailable tools. bat
uses an isolated cache and disables its config file; Zsh runs with `-f`.
Adapter versions and constraints are listed in the [CLI guide](cli-adapters.md).

## Export consistency

Build and compare the exports in an empty temporary directory:

```sh
(
  set -e
  output=$(mktemp -d)
  trap 'rm -rf "$output"' EXIT
  python3 -B build.py --output-root "$output"
  python3 -B build.py --output-root "$output" --check
)
```

The Python suite checks the delivery files and identical bat, Yazi and
Codex CLI XML. The command above also verifies the written files in a clean
directory. To check a deployed mirror or surrounding TOML settings, use the
[mirror checks and exit codes](export.md#check-an-existing-mirror) or
[preview with an explicit source](export.md#preview-a-configuration-mirror).

## VS Code integration

[Run the package and transaction tests](vscode-validation.md#automated-checks)
without opening VS Code. For the installed extension, use a
[separate application and profile](vscode-validation.md#prepare-an-isolated-application).
The background manager modifies the application bundle. A separate profile
alone cannot isolate the test. The [surface checks](vscode-validation.md#workbench-surface-regression-checks)
use Playwright in that isolated environment.

## lazygit integration

Run the focused checks with the installed native tools:

```sh
python3 -B -m unittest discover -s tests/lazygit -p '*_test.py' -v
```

The native test creates its own HOME, XDG directories, Git config, bat cache,
and repository. It loads the generated overlay after a base config, checks
actual color escapes and shared glyphs, searches for README, verifies Iris
delta backgrounds and word emphasis, then switches to rawGit word diff.
It disables auto-fetch and update checks. `lazygit --config` prints defaults
and is not evidence that a theme loaded. A sandbox denying `/dev/tty` must allow
the isolated PTY check; do not silently treat that failure as a successful check.

The Snacks test copies the installed plugin runtime into a temporary directory
and starts Neovim with `-u NONE`. It checks real lazygit output, unchanged parent
environment, absence of a generated overriding theme, and `e` opening the file
in the same Neovim server. The cwd, log, and file-history entrypoint arguments
are checked separately. No LazyVim bootstrap, plugin updates, daily Neovim
configuration, or user caches are loaded. For a nonstandard plugin installation:

```sh
IRIS_SNACKS_PATH=/path/to/snacks.nvim \
  python3 -B -m unittest discover -s tests/lazygit -p '*_test.py' -v
```

### Optional dotfiles check

If your separate dotfiles checkout provides `tests/lazygit_overlays.lua`,
run this command **from that checkout**. It avoids loading your daily Neovim
configuration and plugins.

```sh
nvim --headless -u NONE -i NONE -l tests/lazygit_overlays.lua
```

It uses temporary HOME and XDG directories and calls the actual Zsh environment
module and Neovim override. It compares both entrypoints for unset/empty lists,
empty entries, Iris in different positions, repeated Iris entries, paths with
spaces, and missing files. Other entries keep their relative order, Iris appears
once at the end, and the Neovim parent environment stays unchanged.

### Previous validation

The macOS run used lazygit **0.66.2**, Neovim **0.12.6**, Snacks
**2.31.0** (commit `882c996cf28183f4d63640de0b4c02ec886d01f2`), delta **0.20.1**,
and bat **0.26.1**. The integration does not claim an older minimum version.
The native checks require real terminal access and use the standard library.
Also review focus changes, search, copied/rebase-marked commits, modal dialogs,
narrow windows and staged/unstaged split diffs in the terminal.

The 2026-10-26 isolated run passed all 22 Python cases without skips. Additional
PTY acceptance covered staged/unstaged split diffs, copied commit hash colors,
the native rebase annotation, the help popup, and resizing to 92 columns.
The rebase annotation uses native ANSI yellow in 0.66.2, rather than the exposed
marked-base background fields; see [rendering limits](lazygit.md#colors-and-icons).

## Neovim integration

`tests/neovim_test.lua` checks highlights, Tree-sitter capture colors, semantic
classification, and completion kinds in a complete local integration. It checks
the Noice split, opaque float and plugin surfaces, and LSP reference backgrounds
with transparency both enabled and disabled. It checks Function/Method colors
separately from Event, constructors, macros, and decorators.
Include the [completion mappings](neovim.md#semantic-roles-and-queries) in your
configuration copy.

Because this repository exports only the palette, provide three existing inputs:

- A complete Neovim configuration copy using the generated palette, with
  `iris_nocturne.load()`, `iris_nocturne.semantic`, and the query extensions.
- A parser runtime containing Python, C++, TOML, JSON, YAML, and the regex
  parser used for Python regex injection.
- A query runtime with matching highlight and injection queries.

Follow the [module layout](neovim.md#module-layout) and replace these placeholder paths:

```sh
(
  config_runtime=/path/to/nvim-config-copy
  parser_runtime=/path/to/parser-runtime
  query_runtime=/path/to/query-runtime
  scratch=$(mktemp -d)
  trap 'rm -rf "$scratch"' EXIT
  mkdir -p "$scratch/config" "$scratch/state/nvim" "$scratch/cache/nvim"
  XDG_CONFIG_HOME="$scratch/config" \
    XDG_STATE_HOME="$scratch/state" \
    XDG_CACHE_HOME="$scratch/cache" \
    nvim -u NONE -i NONE -n --headless -l tests/neovim_test.lua \
    "$config_runtime" "$parser_runtime" "$query_runtime"
)
```

The command loads the script and supplied modules/queries without running your
`init.lua` or plugin manager. It tests semantic-token logic without starting a
language server. The highlight checks read the loaded groups; they do not open
Noice, FzfLua, or other plugin windows. Supply the complete configuration and
runtimes before running; the script does not install them.

## Visual review

`--check` does not verify installation, theme selection, or rendering. After
changing integration settings, review the relevant applications:

| Application | Inspect |
|---|---|
| Ghostty | Foreground, cursor, selection, search matches, split dividers, ANSI colors, and optional static background |
| VS Code | [Gradient and solid surfaces](vscode-validation.md#visual-acceptance), split focus, primary/secondary/panel tree states and Sticky Scroll, drag targets, editor Sticky Scroll, multi-file Diff, opaque settings/modal/Peek/widgets, terminal Sticky Scroll and Notebook; repeat with CSS disabled |
| Neovim | Text and syntax; transparent message splits, opaque floating surfaces, reference highlights, statuslines, and switching to/from the fallback theme |
| Yazi and lsd | Directory and language icons, file categories, symlinks, executable states, Yazi inactive tabs, and statusline mode colors |
| fzf and fzf-tab | Matches, current row, multi-selection, previews, and colored completion filenames |
| Zsh | Actual command-line highlighting and autosuggestions |
| bat and delta | Rendered code and diffs; delta blame's whole-line commit colors |
| lazygit | Active and inactive borders, selection, preserved status foregrounds, shared icons and case aliases, search and commit markers, narrow/split diff views, delta/rawGit switching, and Snacks editor return |
| Starship | Prompt colors with the existing module layout |
| btop and Herdr | Panel layers, btop meters and selected rows, active states, and transparency |
| Codex CLI and Claude Code | Theme selection and the syntax/interface areas each format supports |

Check glyphs with your actual Nerd Font and terminal. For isolated shell review,
use temporary HOME/XDG directories, a separate PTY, and `zsh -f`, loading installed
plugins directly. Inspect real terminal rendering as well as emitted control
sequences. Consult the [syntax guide](syntax.md) for classification limits.
