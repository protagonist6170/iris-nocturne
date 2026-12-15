# Keep shared theme inputs independent of application formats

Accepted on 2026-12-15.

The base icon table originated in Yazi, but changes to it also affect lsd
and lazygit. We group data by who consumes it. Shared definitions live in
`theme/`. Native lookup keys and filename spellings stay with the renderers
that interpret them, preserving the upstream version and license information.

The root `build.py` remains callable from a configuration mirror without a
package installation. The generator assembles the selected exports before
the command writes anything, so a malformed input or an unsafe TOML merge
cannot leave a partially updated mirror.

VS Code has its own packaging step because the extension and standalone
exports must contain identical resources. The native theme and stylesheet
share one workbench color mapping. Simpler renderers need no packaging step.
