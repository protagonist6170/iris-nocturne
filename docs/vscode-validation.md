# Validate the VS Code extension

[Documentation](README.md) · [Installed user guide](../ports/vscode/README.md) · [Test suite](validation.md#python-test-suite)

Run commands from the repository root. For runtime changes, run both the
[automated checks](#automated-checks) and the [installed extension checks](#prepare-an-isolated-application).
After VS Code updates, repeat [visual acceptance](#visual-acceptance) because
the workbench selectors can change.

## Automated checks

Python 3.11+ runs the native theme and VSIX checks. Install Node.js to
include the extension's transaction and recovery tests in the same run.

```sh
python3 -B -m unittest discover -s tests/vscode -p '*_test.py' -v
```

For a focused run of the JavaScript tests alone, use the following command.

```sh
node --test tests/vscode/background_test.cjs tests/vscode/extension_test.cjs tests/vscode/settings_text_test.cjs
```

These tests use a controlled host. See [coverage](#transaction-and-recovery-coverage)
for the simulated document lifecycle and failure cases.

## Prepare an isolated application

The background manager modifies application files. Isolate the application bundle,
user-data directory, extensions, shared storage, and sample workspace. A profile
alone is insufficient. The daily application, installed Iris, and settings must
not be changed by validation.

[Build the full export](export.md#build-the-theme) in `dist/`. Have `clangd`
on `PATH` for the C++ checks. Pick a fresh, absolute sandbox path. The
[preparation script](../tests/vscode/integration/prepare.py) requires the
built VSIX and refuses to overwrite an existing sample workspace or settings
file. It creates the settings and sample workspace only.

```sh
sandbox=/absolute/path/to/iris-vscode-validation
python3 -B tests/vscode/integration/prepare.py \
  --root "$sandbox" --export-root dist
```

Extract an official macOS Stable archive under `$sandbox/app/`. Keep the
same shell open. Verify the path below points to the extracted application
before installing anything.

```sh
code_copy="$sandbox/app/Visual Studio Code.app/Contents/Resources/app/bin/code"

"$code_copy" --user-data-dir "$sandbox/user-data" \
  --extensions-dir "$sandbox/extensions" --shared-data-dir "$sandbox/shared-data" \
  --install-extension "$PWD/dist/vscode/iris-nocturne.vsix" \
  --install-extension be5invis.vscode-custom-css@7.5.1 \
  --install-extension ms-python.vscode-pylance@2026.4.1 \
  --install-extension llvm-vs-code-extensions.vscode-clangd@0.6.0

IRIS_VSCODE_VALIDATION_ROOT="$sandbox" "$code_copy" \
  --user-data-dir "$sandbox/user-data" --shared-data-dir "$sandbox/shared-data" \
  --extensions-dir "$sandbox/extensions" \
  --extensionDevelopmentPath="$PWD/tests/vscode/integration" \
  --new-window "$sandbox/workspace"
```

The install command includes the legacy loader only to test migration.
Iris requires no loader. The prepared settings select the native theme without
manual canvas overrides or CSS imports. They disable updates, extension
auto-updates, telemetry and workspace trust for the sample only.

## Run the scenarios

The reusable fixture is excluded from the VSIX. Its guards require the isolated
application, user data, extension directory and sample workspace. Reports go to
`$sandbox/results/`; inspect `failure.json` first. The command palette exposes
these **Iris Validation** scenarios:

| Scenario | Inspect |
|---|---|
| Enable Background | Calls the packaged Iris command, checks retained CSP, then reloads the test window |
| Restore Solid Fallback | Calls Restore Previous Appearance, checks the original workbench hash, and opens the native theme picker |
| Migrate Legacy CSS | Patches through the actual old loader, migrates Iris plus surrounding CSS, switches themes to test automatic disable, then restores the clean workbench |
| Open Split Editors / Open Diff | Gradient alignment, focus veil, selection and diff readability |
| Open Notebook | Existing cells and output without starting a kernel |
| Open Hover / Open Suggestions / Open Find | Opaque widget surfaces |
| Open Settings JSON / Open Settings UI / Open Peek Definition | Opaque editor surfaces |
| Show Sticky Scroll | Coordinated pinned code and line numbers |

1. Start with Iris selected and the solid background active. Wait for
   `native-solid.json` in `$sandbox/results/`. If a check fails, inspect
   `failure.json` before continuing.
2. Run **Iris Validation: Enable Background**. If the theme picker opens,
   select Iris and run the command again. For both Application and User
   settings pick `$sandbox/user-data/User/settings.json` in this isolated default profile.
   Wait for `native-gradient.json`
   after the reload. [Inspect the workbench](#visual-acceptance) while the
   gradient is active.
3. With Iris still selected, run **Iris Validation: Migrate Legacy CSS**.
   Check `migration.json` for CSS order, preservation of personal settings,
   automatic disable on theme change and restoration of the original file.
   The isolated fixture selects Iris for cleanup and finishes in Light Modern.
   The shipped commands leave native theme selection to the user.

Review the reports for TypeScript, Pylance and clangd semantic tokens,
Notebook output, full packaged CSS injection and retained CSP. A successful
install alone cannot establish these results.

The optional GUI validation fixture has an explicit user-save simulation for
its isolated scenario commands. It computes the expected draft from the prepared
default profile on disk and the scenario’s edits before issuing the command.
It verifies the returned resource, its real path and its entire draft before saving.
This helper is excluded from the distributed extension; runtime commands never
save a settings document.

A local `command.json` bridge accepts only a unique request ID and a command in
the fixture's scenario registry. It cannot execute arbitrary VS Code commands.
The production extension has no file-command bridge or test-only automation API.

## Visual acceptance

Review these cases with the background enabled and repeat the relevant checks
with it disabled:

| Area | Acceptance criteria |
|---|---|
| Editor groups | Single and split views share gradient progress; switching focus moves the inactive veil without intercepting input |
| Editor tabs | Check single, multiple and hidden tabs. In multiple mode each strip carries one title gradient across tabs and actions. Check hover, selection, focus changes, horizontal scrolling past pinned tabs, wrapping, dragging and closing tabs in classic and Modern UI. Breadcrumbs below tabs stay clear |
| Native trees and section headers | Both sidebars and the panel have transparent ordinary rows and section headers. Tree hover uses `#A8A2EC10`, active selection `#9DA9FF30`, inactive selection `#9DA9FF20`, and keyboard-only focus `#C6A9FF24` with the iris outline. Hover must preserve selection |
| Tree Sticky Scroll | Pinned SCM and Explorer rows match the gradient in either sidebar and in the panel. Scroll stacked folders and resize the window to check alignment. Check for a thin `#A7A1CF3B` separator, no text bleed and a single highlight |
| Tree drag and drop | Target feedback uses one `#C6A9FF40` layer, including selected targets and list/container targets, with iris insertion lines. Pinned targets retain their solid fill and active/inactive indentation guides use `#B1B6D040`/`#B1B6D01F` |
| Editor Sticky Scroll | Check pinned code and line numbers against the gradient at the same height in a neighboring group, including in a lower split. Check nested rows on hover for bleed and a single tint. The separator uses `#C9A1FE52`. Floating editors keep `#2C255B` on pinned rows. Peek Definition and Peek References share `#352B65` across the title, results, preview, and pinned rows |
| Other interaction states | Check the default hover (`#C6A9FF1C`) on toolbars, tabs and extension results. Extensions use tree selection colors even when hovered. Expect `#514183` on the current menu, Quick Input, Quick Fix, breadcrumb, Peek or completion row, including on hover. Check for a single fill on connected tabs |
| Multi-file Diff | File headers add `#9DA9FF1C` over the local gradient. When pinned, the same tint covers an opaque `#2C255B` backing. Scroll between files and check for bleed or code movement in standard and compact layouts |
| Information popups | Hover Git Blame, a symbol, and a diagnostic. Check parameter hints, completion details, token inspection, editor messages, toasts, tour tips, voice indicators, and browser pause messages. Expect `#352B65` with no image or glass, including pointers, sidebar and panel menus, debug exceptions, Peek and popups inside floating editors. Check `#7969AC` borders and `#C6A9FF` focus outlines. Inline code uses `#9DA9FF24` in popups and `#463B72` in Settings |
| Quick Input | Open the Command Palette, then delete and retype `>` to switch between Quick Open and the Command Palette. Check the opaque `#352B65` fill through the input, with no matches and after moving the picker |
| Other panels | Settings, modal editors, Accessible View and onboarding each fit the original window gradient to their bounds without a tint. Completion, Quick Fix, menus, dialogs, Find, Rename, filters, debug toolbar, Inline Chat and the notification center retain their solid fill after resizing |
| Welcome page | Walkthrough tiles use `#403374` and brighten on hover. The onboarding card and its nested editors share one gradient over the native `#0006` overlay and 8px blur |
| Code | Python, C++, TS/TSX, Markdown, and configuration files preserve shared syntax categories and readable diagnostics and diffs |
| Column rulers | Check a default ruler (`#B1B6D02E` in gradient mode) next to a ruler with an explicit color. Verify the explicit color survives, and no lines appear when rulers are disabled |
| Secondary sidebar Chat | The input frame and embedded editor share `#271F50`. Verify the placeholder stays `#929FC1` and the border changes from `#665892` to `#C6A9FF` on focus. Inline Chat keeps the popup surface |
| Line and reference highlights | Move the cursor from top to bottom and check `#9DA9FF1C` over the gradient. Check line, gutter, all and none modes. Reads use `#3F589566` with a blue underline and writes use `#1E717066` with a teal underline. Passive text matches stay unchanged |
| Terminal | Pin a command with long output. Check the local gradient under `#9DA9FF10`, a thin separator, and a single hover tint across the prompt margin and text. Try editor, sidebar and panel terminals. ANSI backgrounds and selection remain legible |
| Notebook and Output Sticky Scroll | Notebook headings follow the editor gradient with a thin inset `#A7A1CF3B` separator. Check hover, folding and scrolling above code and Markdown cells. Floating editors keep `#2C255B`. Output scopes and gutters follow the local panel or sidebar gradient with the same separator as pinned code |
| Window changes | Resizing, changing panel height/visibility, scrolling, and relocating views preserve gradient alignment and usable controls |
| Solid fallback | Disable the gradient. Check the frame (`#211A43`), sidebars, inactive tabs and panel (`#271F50`), editor and terminal (`#2C255B`), active tab (`#403374`), status bar and popups (`#352B65`). Verify the selected result (`#514183`) and focus outline (`#C6A9FF`). Verify that enabling the gradient adds only the seven transparent canvas overrides and disabling it restores any prior canvas values |

A successful installation or byte comparison does not verify rendering. Repeat
visual review after VS Code upgrades because DOM selectors are not a stable
extension API.

In VS Code 1.143.1, Modern UI's native `!important` section-header rules use
`sideBar.background` or `panel.background`, overriding the section-header theme
tokens in solid mode. Verify those tokens and the actual regional surface
separately. The optional gradient CSS explicitly handles these headers; the
native fallback does not require CSS injection.

Native Modern UI may also paint popup backgrounds in a frosted-glass `::before`
layer while the popup element itself is transparent. Inspect that backing layer
and the theme color separately in solid mode. With the gradient enabled,
verify the background image and glass layer as well as the base color.

## Workbench surface regression checks

Launch the isolated application with `--remote-debugging-port=9333`, install the
generated Iris package, and enable its gradient. A fresh profile shows the native
welcome card. With Playwright available in the validation environment, run:

```sh
node tests/vscode/integration/surfaces.cjs \
  --root "$sandbox" --output "$sandbox/results/surfaces" --require-onboarding
```

If Playwright is bundled outside the checkout, set `NODE_PATH` to that environment's
`node_modules` directory. It is an optional validation dependency and is not
packaged with Iris. Omit `--require-onboarding` to check only the inert fixtures
after the welcome card has been dismissed.

With the prepared macOS window focused and the welcome card dismissed,
pass `--check-pickers` to exercise Quick Open, the Command Palette, and symbol
search in the same input. These checks use the default keyboard shortcuts.

With the welcome card dismissed and the vertical Activity Bar beside Explorer
in the floating layout, pass `--check-sidebar-border` to check the screenshot
for a notch where the two top borders meet. In Modern UI with connected tabs,
this also checks the vertical divider and title rules. Use a single editor
tab at default density and repeat with split editors. Both sidebars and
the editor titles should share a vertical gradient and a 32px height.
The editor content should still start 35px below each title's top edge.
Check for a dark gap at the curved top of
the divider and a square join at the title rule. Repeat with the primary
sidebar on the right. Hide the Activity Bar and run without
`--check-sidebar-border` to check the gradients alone.

With the welcome card dismissed and the prepared workspace open in Explorer,
pass `--check-tree-rows` to exercise hover, active and inactive selection,
and keyboard focus on real file rows. The check also applies temporary drop
markers to the row and its containers to verify that the drop color is painted
once. It records expected and computed styles in `tree-rows.json` under
`--output`. Drag gestures and pinned rows are covered by visual acceptance.

The script decodes the local PNG referenced by the workbench and checks the
real welcome card and its backdrop. It also constructs
inert native-class fixtures inside the running workbench, so VS Code's installed
CSS and the generated Iris CSS determine their actual computed backgrounds.
These cover dictation, inline and sidebar chat, editor tabs, column rulers,
terminal voice, action lists, browser pause messages, sticky rows in editors,
Peek, Notebook, Output and Terminal, and the multi-file diff canvas and
pinned headers. The fixtures also check popup borders, inline code and the
current row in Quick Fix, breadcrumb and Peek lists. A translated file header must
cover the code beneath it without shifting the diff. Check the rendered terminal
separately because xterm also draws a canvas behind pinned text.
No microphone capture, account sign-in, or assistant request is started. These
fixtures validate styling, not those features' interaction flows. The ordinary
editor canvas is a negative control and must remain transparent. Fixtures are
removed after inspection, and reports and screenshots go only to `--output`.

## Restore the test environment

After verification, restore the test application, close it, and remove its root,
archive and reports. Keep reusable fixture source, not screenshots from every
run. Keep only the current generated exports in `dist/`. Recovery records
in Iris’s local extension storage are functional data and must remain while Iris
manages the background. The application-side `.iris-nocturne/` directory is the
shared lock location, not the settings or workbench backup store.

## Transaction and recovery coverage

The settings text tests exercise escaped keys,
comments, CRLF and nested theme colors directly on JSONC strings.
Background checks cover the upgrade from inline CSS, PNG repair, ownership
conflicts, recovery after interrupted image writes, idempotence, conditional
restoration, CSS migration/order, resource failures, application locks, version
reapplication and read-only inspection. Fault injection exercises progress
checkpoints, uncertain edits, partial file rollback and retries that must preserve
later personal values and original backups.

The extension tests run the shipped entry point and adapter with a controlled
VS Code host. Each settings document has separate draft and disk contents;
effective configuration and notifications advance only when explicitly delivered
from saved contents. Fixture operations explicitly edit drafts, save documents,
or deliver configuration; saved-setting changes combine these steps. A shared
test helper injects selected rename failures and restores the filesystem method.
WorkspaceEdit preparation models the native active editor's
minimization: unannotated empty edits disappear and lose their final version
constraint, while metadata retains the constraint without changing text. Original
edit counts determine the RPC result. Closing a document retains its old text
and version; reopening creates a distinct model at the same URI. Production
`document.save` and unguarded `configuration.update` calls are rejected by the host.

Focused scenarios cover user drafts entered after edit application, manual saves
that cannot awaken an old command, Restore/Enable interleavings, independent
application/profile files, scope changes before configuration delivery, focus on
an unrelated settings.json, and retargeted file identities. They also verify
JSONC local edits, Reapply backups, startup recovery errors and pending cleanup
notifications. The native theme remains outside background writes. All files
live in temporary directories removed after the tests.

Zero-delta Enable and Disable tests keep the model dirty while its fields appear
to need no edits; both must reject without committing the background or deleting
backups. Another test changes the scope of an unchanged managed field before
re-running a review. Queue tests distinguish a command issued before a new review
was ready from a fresh command after saving that only waits behind read-only
theme checks. No new journal progress states are used for admission timing.
Undo tests pause journal persistence after planning, perform a real edit and
Undo, and assert identical text with two version increments. Both empty and
nonempty deltas must reject that snapshot. Another zero-delta Disable test
changes skipped fields at the same boundary and verifies that original backups
survive for retry. Admission tests delay journal reads and save after commands
were issued: neither an absent journal nor one consumed by an earlier Enable
can admit an old request. Saved-review tests pause profile IO after application
settings were checked, then either save a new managed value or enter a draft in
the application document; both must retain the review without committing files.
Native-preparation tests change an active document while the RPC is preparing
both an empty delta and a partial edit with an unchanged routing document. They
verify rejection across all resources and preserve original backups for retry.
Close/reopen tests pause planning, stage document opens and saved-review reads;
they verify that old closed references cannot approve an operation or overwrite
the new model's draft. Already restored settings after restart need no empty RPC.

## Historical validation

For current platform support, see [compatibility](../ports/vscode/README.md#compatibility).
The following results describe a previous run.

The October 2026 baseline used Iris **0.1.0**, official macOS VS Code Stable
**1.143.1**, and legacy loader **7.5.1**. At that time the syntax, ANSI palette,
gradient image and rendered CSS rules matched the previous visual release.
The 2026-10-25 isolated run passed the fresh enable/reload cycle and migration
through the actual legacy loader, including mixed CSS order, automatic disable
on theme switch, personal-setting preservation, and byte-identical workbench
restoration. Pylance 2026.4.1 emitted 68 Python semantic tokens, clangd 0.6.0
emitted 34 C++ tokens, and TypeScript emitted 29 TSX tokens; the Notebook
contained three cells and two existing outputs. The Python suite passed 17
cases, including the Node transaction/recovery tests.
