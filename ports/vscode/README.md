# Iris Nocturne for Visual Studio Code

A dark theme with iris-blue symbols, a solid blue-violet canvas (`#2C255B`),
and an optional purple-to-blue workbench gradient. Iris covers the editor,
sidebars, integrated terminal, and Jupyter Notebook. Fonts, file icons, product icons, keybindings,
language services, and workspace layout remain under your control.

**Version 0.1.37** includes the theme, iris icon, local background PNG, background
manager, settings example, this guide, and the MIT license. Share only
`iris-nocturne.vsix`. No separate image download or CSS loader is needed.

## Compatibility

The native theme requires VS Code `^1.90.0`. Background management supports
**official macOS VS Code Stable**, validated with **1.150.0**. It modifies the
application's workbench file because VS Code does not offer an official API for
workbench CSS. Application write access is required. Installation-integrity
warnings remain enabled; the original Content Security Policy (CSP) is retained.

The patch is application-wide. Use the same profile to manage the background
that enabled it, and reload other windows after changing it. Different windows
do not have independent gradient switches. The native solid theme remains usable
without enabling the gradient, including on unsupported platforms.

Python, C++, and TypeScript/TSX are the primary language targets. Semantic detail
depends on your installed language providers. Notebook renderer-owned content
and extension-owned webviews retain their own styling.

## Install the theme

Download `iris-nocturne.vsix` from [GitHub Releases](https://github.com/protagonist6170/iris-nocturne/releases) or use a local build. The standalone JSON in `themes/` is the color theme only.

1. In VS Code, press `Cmd+Shift+X` to open Extensions.
2. Open **... > Install from VSIX...** and select `iris-nocturne.vsix`.
3. Reload if prompted. Run **Preferences: Color Theme** from the command palette
   (`Cmd+Shift+P`) and select **Iris Nocturne**.

The solid theme is ready. Installing the extension and selecting its theme do
not patch the application. To read this guide later, select Iris in Extensions
and open **Details**. It is also installed as the extension's `README.md`.

If the gradient is already enabled, run **Iris Nocturne: Reapply Background**
after upgrading to 0.1.37. This refreshes the gradient stylesheet. If you
enabled the gradient with 0.1.36, the command also prepares removal of the
old color defaults that Iris recorded and you have left unchanged. Review and
save any draft, repeat the command, then reload. Solid users can skip this step.

To upgrade from 0.1.0, install the new VSIX over the existing extension. If
you used the legacy CSS Loader to inject a background, keep it installed
until you complete the migration below. Record your previous theme if you
wish to return to it later.

## Enable the gradient

1. Select **Iris Nocturne** with **Preferences: Color Theme**. If you run Enable
   Gradient while another theme is active, Iris opens this native picker and ends
   that command. Selecting a theme does not enable the gradient.
2. Once Iris is active, run **Iris Nocturne: Enable Gradient**. On first use,
   choose the default profile's Application `settings.json` and this profile's
   User `settings.json` in the file selectors. They may be the same file. You can
   open them through VS Code's Preferences commands to check their paths first.
3. If Iris prepares settings drafts, review them and save the files yourself.
   Iris never saves settings documents. Run **Enable Gradient** again to commit
   the background; saving or switching themes cannot resume the earlier command.
4. After the success notification, choose **Reload Window**, and reload the other
   open windows of this VS Code application.

Iris records the selected resource URIs and their resolved file paths with the
original setting values. Editor focus does not select a settings resource. If a
file identity or `applyToAllProfiles` routing changes, Iris stops and retains the
records instead of applying a backup to a different document. Existing settings
drafts must be saved or undone before a new review can be prepared.

Iris locates its own background, records the managed settings, backs up the
workbench, and prepares the custom title bar and theme-scoped colors for review.
Unrelated settings and comments stay in place. No CSS URL
or manual CSP editing is needed.

The canvas overrides are `terminal.background`, `terminalStickyScroll.background`,
`terminalStickyScrollHover.background`, `minimap.background`,
`editorGutter.background`, `notebook.cellEditorBackground`, and
`notebook.outputContainerBackgroundColor`, scoped to `[Iris Nocturne]` inside
`workbench.colorCustomizations`.

These seven transparent canvases are the only color overrides. Both modes
read control colors from the native theme. The optional stylesheet adds the
background image and translucent layers. You can inspect the managed fields
in `background/settings.example.json` without copying them into your settings.

If Workspace settings override the managed settings, Iris stops and identifies
the conflicting key. Adjust that override yourself before retrying. Permission
or compatibility errors also stop the operation; Iris does not elevate its
permissions or make broad ownership changes.

## Migrate an existing CSS Loader installation

Select the Iris theme, then run **Iris Nocturne: Enable Gradient** with the old
loader still installed. Iris
recognizes **Custom CSS and JS Loader 7.5.1** application markers and reads its
original workbench backup. It checks all imports before changing anything.

- The old Iris import is replaced with the bundled background in the same order.
- Other CSS is retained in order and recorded in **Iris Nocturne: Custom Css
  Imports** (`irisNocturne.customCssImports`), a machine-local setting.
- The old loader's Imports array is cleared after the transaction succeeds.
  The loader is left installed; uninstall it later if no longer needed.
- JavaScript imports, unreadable CSS, missing original backups, and unknown
  patches stop migration. Nothing is silently dropped.

CSS imports can be local `file:` URLs or HTTP/HTTPS URLs. The loader's URL
variables, including `${userHome}` and `${env:NAME}`, are resolved when you
explicitly apply the background. Imported CSS is embedded with the same relative
URL behavior as the legacy loader. CSP continues to constrain external resources;
Iris never relaxes the policy to make an import work. Iris does not execute
custom JavaScript. Do not enable the old loader again after migration.

After Iris reports success and the window has reloaded, uninstall **Custom CSS
and JS Loader** from Extensions. You can then remove its empty
`vscode_custom_css.imports` and unused `vscode_custom_css.statusbar` settings;
preserve all other settings. Do not run the old loader’s restore command after
Iris has taken over the application. Iris keeps its own original-workbench and
settings records in local extension storage, so neither the old extension nor
its old backup is required after successful migration. Keep Iris’s recovery
records while it manages the background.

To change managed CSS, edit **Iris Nocturne: Custom Css Imports**, select the Iris
theme, and run **Iris Nocturne: Reapply Background**. Like Enable Gradient, if
Reapply opens the theme picker, select Iris and run Reapply again. Remote CSS is fetched only during an
explicit enable, migration, or reapply operation, not on each startup.

## Disable or restore

| Goal | Command |
|---|---|
| Keep Iris with solid backgrounds | **Iris Nocturne: Disable Gradient** |
| Return to the appearance before enabling Iris | **Iris Nocturne: Restore Previous Appearance** |
| Switch to a different color theme | Choose it with **Preferences: Color Theme**; if cleanup needs settings changes, review/save them and run **Disable Gradient** to finish |

After any background change, reload this and other open windows. Disabling the
Iris gradient retains other CSS taken over during migration. A workbench patch
may therefore remain while those imports are still managed.

Disable, Restore and Reapply use the same review/save/re-run boundary as Enable.
Restore Previous Appearance opens the native theme picker only after its
background transaction completes. If a review is already pending, another
command cannot finish it: run the original command after saving, or undo the
reviewed settings edits and save before choosing a different command.
Older versions recorded both Disable and Restore reviews as `disable`. After an
upgrade, finish such a saved review with **Disable Gradient**. To choose a theme
afterward, open **Preferences: Color Theme**.

Your latest native theme choice is preserved. Cancelled pickers, delayed theme
commits, settings saves and startup Recover never resume an earlier Enable.
Startup does not open a theme picker. Theme reconciliation may prepare cleanup
drafts, but it does not save them or report the gradient disabled until you run
Disable Gradient to finish.

Restoration operates field by field. Values edited after enabling Iris are
preserved. A document edited before a review is applied rejects the whole stale
WorkspaceEdit. A new draft entered after application stays unsaved until you
choose to save it; Iris does not issue a save request. On the next explicit
command, it checks clean documents, saved contents, field values and resource
identities before committing the application files. Conflicts stop the operation
and retain its original records. Iris never writes the native theme setting,
including when reading older records that managed it.

These checks also run when no setting needs a text change. Unsaved drafts cannot
enable the background or cause Disable to discard original backups. Re-running a
review checks every managed field's resource and scope, including fields that
already had the desired value and needed no edit.
The fields to change and the fields to preserve are decided from the same clean
document snapshots. Iris checks their text and document versions again before
submitting the WorkspaceEdit, including unchanged documents when the delta is
empty. An edit followed by Undo still invalidates the captured version, even if
the text matches again. On a saved re-run, all participating documents are
checked together after the last file read, so a later read cannot hide an edit
to an earlier document. Closing and reopening a settings document also invalidates
any in-flight check holding the old document; new drafts remain untouched.

**Before uninstalling Iris**, run Restore Previous Appearance. If other managed
CSS remains and you want to remove all Iris-managed injection, clear
`irisNocturne.customCssImports`, run Reapply Background, and then run Restore
Previous Appearance again. Once the workbench is clean, Iris can be uninstalled.
Uninstalling an extension alone does not remove CSS already injected into the
application.

## Updates and recovery

Iris detects a changed VS Code version or workbench and offers **Reapply
Background**. It does not patch a new installation automatically. Reapply checks
and backs up the current version; it never restores an older workbench over a
newer application. Internal UI selectors can change, so recheck the visual
result after updates. If the gradient is enabled, run Reapply Background after
installing a VSIX with updated Iris assets.
When upgrading from 0.1.24, run **Reapply Background** and reload the window
to replace the inline image with the packaged PNG.

Iris places `iris-nocturne-dark.png` beside `workbench.html` when enabling the
gradient. Its relative URL includes the image hash so updates refresh the
cached background. Reapply restores a missing PNG. Disable and Restore remove
the copy only if it still matches the recorded hash. If another file occupies
that path, move it aside before reapplying.

When upgrading from 0.1.15 or earlier, review and save the two Terminal Sticky Scroll
colors if prompted, then run **Reapply Background** again and reload the window.

Original workbench bytes, application identity, expected hashes, settings, and
recovery records live in Iris’s machine-local extension storage, outside the
versioned extension and application folders. They survive extension and application
updates. The application’s `.iris-nocturne/` directory holds the shared operation
lock. Keep these recovery records while Iris manages the installation. The manager
uses an application lock and a recovery journal; an interrupted operation offers
**Recover** at the next startup. Manage recovery from the original profile.
Never delete an active lock or recovery journal to bypass an error.
If a requested recovery cannot proceed, Iris displays the reason, including when
manual reconciliation is required.

The journal keeps the original workbench/state, the intended result, each
participating settings file’s identity, and the original and intended values
of changed settings. Full settings text and editor versions are used in memory
when preparing the draft. Existing journals with full settings snapshots can
still be recovered. Per-field progress records
whether an edit started and whether the host confirmed its application. A
confirmed model edit is not a confirmed disk save. Only re-running the same
command can finish a review after a manual save. Recover cannot complete an old
Enable on your behalf.
Commands already waiting in the queue before a review finished also cannot serve
as that re-run. Each request also records which documents were unsaved when it
was issued; saving them while that request waits cannot authorize it to finish
the review or start a new transaction. This remains true if a preceding command
has already consumed the review. Issue a new command after saving. Read-only
theme checks ahead of that new command do not make it an older request.

If an edit result or completion checkpoint is uncertain, Iris leaves the current
drafts, settings and recovery records in place and stops. Matching a planned
value does not establish ownership. Older settings records without resource
identity also require manual reconciliation. Do not delete the journal to bypass
these checks.

If the later workbench/state commit fails, Iris rolls those files back and keeps
the review and original settings backups for retry. It does not undo or save the
user's manually saved settings. Completed legacy undo records are not replayed.

If Iris reports an external modification, stop and restore that modification
with its own tool before retrying. If the application cannot be restored, quit
VS Code and replace the application with an official clean copy. Your settings
are stored separately. Compare the saved settings records before changing them,
and preserve unrelated edits. Never copy an older version's workbench HTML into
a newer application.

## VSCodeVim

VSCodeVim reads the theme's search backgrounds. To also use its text colors
and the purple match fill for yanks and substitution previews, merge these
entries into User settings. These are optional VSCodeVim preferences, separate
from the gradient manager. They follow the active theme when you switch.

```json
{
  "vim.searchHighlightTextColor": "var(--vscode-editor-findMatchHighlightForeground)",
  "vim.searchMatchTextColor": "var(--vscode-editor-findMatchForeground)",
  "vim.highlightedyank.enable": true,
  "vim.highlightedyank.color": "var(--vscode-editor-findMatchHighlightBackground)",
  "vim.highlightedyank.textColor": "var(--vscode-editor-findMatchHighlightForeground)",
  "vim.substitutionColor": "var(--vscode-editor-findMatchHighlightBackground)",
  "vim.substitutionTextColor": "var(--vscode-editor-findMatchHighlightForeground)"
}
```

Type `/cache` in a file containing several occurrences. During incremental
search the current match should be gold and the others purple. Add
`"vim.hlsearch": true` to User settings to keep all matches purple after
Enter. Use `:nohlsearch` to clear them. Try `2yy` and preview `:%s/cache/item/g`
without confirming it. Both use purple.

## Check the result

Inspect single and split editors, switch focus, and open Python, C++, TSX, the
terminal, and a Notebook with existing output.

| Region | Solid mode | Gradient mode |
|---|---|---|
| Title bar and Activity Bar | Deep violet `#211A43` | Original blue-violet frame and gradient rail |
| Sidebars, panel and inactive tabs | `#271F50` | Purple-to-blue gradient |
| Editor and terminal | `#2C255B` | Original background image and panel gradient |
| Active tab | `#403374` | `#9DA9FF30` |
| Standard status bar | `#352B65` | Window gradient |
| Active tree row | `#514183` | `#9DA9FF30` |
| Tree row after focus leaves | `#3A3068` | `#9DA9FF20` |

Both modes use violet popups (`#352B65`), current results (`#514183`), borders
(`#7969AC`), focus outlines (`#C6A9FF`) and editor selections (`#9877FF66`).
The default hover tint is `#C6A9FF1C`. Buttons, tiles and sliders blend it
with their own base color. Keyboard focus uses `#C6A9FF24`.

In solid mode, the sidebar title and tab strip match the sidebar. Editor
splits and panel dividers use `#554983`. In gradient mode, a subtle veil covers
inactive editor groups. Unfocused active tabs use `#9DA9FF18`. Trees use
a lighter hover tint (`#A8A2EC10`). Hovering a selected tree row or extension
result preserves its selection.

Find follows Neovim's `CurSearch` and `Search` colors. The current match uses
dark text on gold (`#FFD18A`). Other matches use near-white text on solid
purple (`#6B579C`), even over the blue end of the gradient. The Search Editor
uses the same purple fill. Gradient mode also applies the near-white match
text to the Search Editor and Search sidebar.

Whitespace and column rulers in solid mode follow Neovim's `Whitespace` and
`ColorColumn`. In gradient mode, default rulers use a translucent blue-gray
(`#B1B6D02E`). Columns with explicit ruler colors keep those colors.
Completion matches use lavender (`#D2B5FF`) and brighten to `#E1D6FF` on
the selected row. Quick Open uses the same light match color as FzfLua.
Links use light blue, ignored files use Neo-tree's muted blue-gray, and
the debug start icon uses the green of Neovim's debugger play control.

In gradient mode the current line adds a translucent iris tint (`#9DA9FF1C`)
over the local background. Where the language service distinguishes reads
and writes, reads use blue and writes use teal. Gradient mode uses a lighter
fill with a thin matching underline for each. The matching bracket pair uses
a violet outline and light text.
In diffs, check the changed characters inside each tinted line.

Linked tags keep a softer lavender tint. Peek keeps
syntax colors and uses a lighter tint in the results list. Find and Peek
matches have no outline. In a diff, the active move uses a
stronger violet for both outlines and the connecting arrow. Debug inline values
use a blue tint, and the current execution line uses a separate teal tint.
The Source Control graph uses sky blue, lavender, and teal for its first three
lanes and iris blue for the base reference. Reference labels share these colors.

Popups stay opaque in every region, including
inside floating editors. This covers the Command Palette, Quick Open, Git Blame,
documentation, diagnostics, completion, Quick Fix, Find, Rename, Inline Chat,
menus, breadcrumb pickers, debug exceptions and notifications. Peek titles,
results, previews and pinned lines share that fill. In gradient mode, popup
inputs reveal the same surface through their borders. Moving a popup or
scrolling the code beneath it leaves its color unchanged.

Native macOS menus and dialogs keep their system appearance.

In gradient mode, floating editors, Settings, onboarding and Accessible View
each fit the original window gradient to their own bounds without an extra tint.
Pinned tree rows and Output scopes match the local gradient in both sidebars
and the panel. Terminal commands add a subtle tint over that gradient or
the editor image. Pinned code, line numbers and Notebook headings follow
the window gradient at the height of each editor split. Floating editors
keep an opaque `#2C255B` backing for those rows. All pinned rows cover the
text scrolling underneath. A soft violet line separates pinned code and
Output scopes from the text below. Notebook headings use the same thin
separator as pinned tree rows.

Multi-file diff headers share the current-line tint over the editor gradient.
When a header pins over code, it uses an opaque `#2C255B` backing under that tint.

Extension updates have an inset notice. In gradient mode, the Preview badge in
extension details uses a muted violet fill (`#6A6196`). Ordinary input fields,
dropdowns and the Chat input in the secondary sidebar share `#271F50`.
Chat and filter placeholders stay at `#929FC1`. Inline code uses `#463B72`,
except in gradient-mode popups where it uses a translucent tint (`#9DA9FF24`).
Inlay hints use `#BBC0DA`.

In gradient mode, both sidebar titles, the panel title, single editor titles
and multi-tab strips share a translucent vertical gradient. Inactive tabs
reveal the strip. Pinned tabs cover filenames scrolling underneath.
In the floating Modern UI layout,
the default single tab matches the 32px sidebar titles. The remaining 3px
below the title keep the first line of code in place, including in split
editors. Compact and multiple tabs retain their native heights.

With Modern UI connected tabs, the primary sidebar and single editor titles
share the secondary sidebar's bottom rule. The vertical Activity Bar divider
curves at the top of the floating frame and meets the sidebar title rule at
a right angle on either side of the window.

Warning icons in the status bar use amber, while
offline and error icons use coral. Their labels keep the light foreground.

## Package and development

The generator packages this guide verbatim as the installed README. A source
checkout builds five files under `dist/vscode/`. Keep `iris-nocturne.css` and
`iris-nocturne-dark.png` together when inspecting the standalone exports.
The other files are `iris-nocturne-color-theme.json`, `settings.example.json`
and `iris-nocturne.vsix`. Only the VSIX needs to be distributed.

The native theme reuses shared TextMate rules, semantic categories, and all
16 terminal ANSI colors. Two foreground overrides match Neovim's comment
warnings and hints when a grammar exposes `comment.warning` or `comment.hint`.
The extension icon is a 256 by 256 PNG. Its editable
source in the checkout is `ports/vscode/extension/icon.svg`. Builds use
Python's standard library. The background manager uses VS Code and Node built-ins,
with no runtime package dependencies. Local validation fixtures are excluded
from the VSIX.

`ports/vscode/extension/managed-appearance.json` defines the title bar and
seven transparent canvases. The build packages this file unchanged and adds
the manually selected theme to the settings example. Conditional restoration
and legacy migration rules remain in the background manager.

## References

- [Install an extension from a VSIX](https://code.visualstudio.com/docs/configure/extensions/extension-marketplace#install-from-a-vsix)
- [Select a color theme](https://code.visualstudio.com/docs/configure/themes)
- [VS Code user settings](https://code.visualstudio.com/docs/configure/settings#user-settings)
- [Workbench extension restrictions](https://code.visualstudio.com/api/extension-capabilities/overview#restrictions)
- [Legacy Custom CSS and JS Loader](https://github.com/be5invis/vscode-custom-css)
