# CLI adapters

[Documentation](README.md) · [Shared icons](#icon-mapping-and-consumer-limits) · [lazygit in Zsh](../ports/lazygit/README.md#shell-loading)

These adapters share colors across file listings, completion, fuzzy finding, and
Zsh input. They target true-color terminals, inheriting the terminal background
except for states such as fzf's current row. Layout and keybindings stay in your
configuration.

## Shell load order

Set `XDG_CONFIG_HOME` to your configuration directory. Install the
[generated files](README.md#application-setup) there and add these steps to
your shell setup. The snippets skip unreadable optional files.

1. For ANSI or fixed RGB colors, load [shared file colors](#shared-file-colors)
   before completion starts.
2. Load the [fzf color argument](#fzf-and-fzf-tab) before initializing fzf.
3. After loading fzf-tab, append that argument to its effective `fzf-flags`.
4. Load the [Zsh styles](#zsh-highlighting-and-autosuggestions) after
   autosuggestions and fast-syntax-highlighting.
5. [Start a new shell](#verify-and-activate) and inspect the result.

## File colors and icons

### lsd configuration

Place `colors.yaml` and `icons.yaml` in `$XDG_CONFIG_HOME/lsd/`. For lsd
1.2.0, merge this selection into your existing config to load metadata
colors for permissions, dates, sizes, users and Git status.

```yaml
color:
  when: auto
  theme: custom
```

Keep `icons.theme: fancy` to use the `icons.yaml` override.

### Shared file colors

To follow the terminal palette, source [the ANSI table](../ports/ls-colors/iris-nocturne-ansi.sh).
Both variants use the same file classifications. Choose one per shell.

For fixed Iris Nocturne colors, install [the RGB table](../ports/ls-colors/README.md) and source it before running lsd/fd or initializing completion.

```zsh
[[ ! -r "$XDG_CONFIG_HOME/ls-colors/iris-nocturne.sh" ]] ||
  source "$XDG_CONFIG_HOME/ls-colors/iris-nocturne.sh"
# Load your existing completion.zsh next, keeping its list-colors settings.
```

The table replaces inherited file colors and explicitly covers base types and
special permissions. File attributes take precedence over extensions:

| State or category | Palette role |
|---|---|
| Symlink | `comment` |
| Broken symlink | `error` |
| Executable | `added` |
| setuid / setgid | `warning` |
| Directory | `type` |
| Image | `preprocessor` |
| Audio / video | `warning` |
| Archive | `constant` |
| Document | `added` |
| Ordinary file / source code | `foreground` |

`colors.yaml` controls lsd metadata; `LS_COLORS` controls filenames in lsd, fd,
and completion. Keep completion's existing `list-colors` configuration. The
extension list uses the final suffix, while Yazi matches MIME types, so their
file-type coverage differs.

### Icon mapping and consumer limits

Yazi, lsd and lazygit start with [base filename and extension mappings](../theme/icons/base.toml)
from Yazi 26.9.1. The [purpose table](../theme/icons/purposes.toml) overrides
shared names for directories, README files, licenses, dependency manifests,
lockfiles, Docker, Git and tool configuration. Other language and framework
glyphs retain their original mappings. Your terminal supplies the Nerd Font.

1. For a shared rule, choose one glyph and a [palette role](../theme/palette.json)
   in the purpose table. Use lowercase names in `dirs`, `files` or `exts`.
   The [loader](../generator/source.py) normalizes names and rejects conflicting
   rules for the same key within a category.
2. For a family such as `README.*`, add a `**/readme.*` glob for
   [Yazi](../ports/yazi/README.md#file-icons). Provide explicit names for lsd and
   lazygit, which omit globs.
3. For mixed-case lazygit names, check the [exact spellings](#lazygit-shared-icons).
   A shared `readme.md` entry needs the `README.md` spelling for that lookup.
4. Run the [test suite](validation.md#python-test-suite) and inspect
   [the rendered icons](validation.md#visual-review) in all three tools.

### lsd icon matching

[The lsd key table](../renderers/lsd-icons.toml) covers all built-in filename and extension keys in lsd
1.2.0 before the shared overrides; review new keys when upgrading. Equivalent
case-insensitive glyph mappings are merged, while conflicts fail generation.
lsd looks up exact names before extensions and type fallbacks. It uses one name
table for both files and directories, so a known directory name takes its
directory purpose icon even if a regular file shares that name. Yazi keeps the
two tables separate. Yazi-only globs are omitted from lsd; common environment,
README, and Docker spellings are listed explicitly for lsd instead.

lsd colors the icon and filename together: a script can keep its language glyph
while taking the executable color. Yazi supports separate icon colors, using
palette roles for purpose icons and retained colors for other language glyphs.
lsd has no hovered-folder state; both integrations use your installed Nerd Font.

The pinned interfaces are documented in lsd's [theme guide](https://github.com/lsd-rs/lsd/blob/v1.2.0/README.md#color-theme),
[icon implementation](https://github.com/lsd-rs/lsd/blob/v1.2.0/src/icon.rs), and
[filename renderer](https://github.com/lsd-rs/lsd/blob/v1.2.0/src/meta/name.rs).

### lazygit shared icons

The [lazygit overlay](../ports/lazygit/README.md#install-the-overlay) uses the same resolved file,
directory, and extension rules. Like lsd, it has a single filename table;
directory purpose rules win same-name conflicts. Icons have their own colors,
matching Yazi, while Git status text keeps lazygit's own colors. lsd instead
colors the icon and filename together.

lazygit 0.66.2 matches exact basenames case-sensitively, then lowercase final
extensions. Its built-in filename rules precede extension overrides.
[The filename table](../renderers/lazygit-filenames.toml) records native and
common spellings so the renderer can override them with shared rules. It
contains no glyphs or colors.
Update that list when upgrading lazygit or adding a mixed-case filename rule.
For example, both `readme.md` and `README.md` use the documentation icon, and
`Cargo.toml` uses the package icon rather than the native Rust icon.

Yazi globs are omitted; common environment filenames remain explicit rules.
Arbitrary mixed-case names are not enumerated. Unmatched files/folders,
submodule and worktree fallbacks, expanded-folder states, and Git UI symbols
retain native behavior. The native interface cannot replace generic default
file/folder glyphs. The base configuration selects Nerd Font 3 and enables file icons.
The overlay supplies the glyphs and colors for both terminal and Snacks.

## fzf and fzf-tab

Before initializing fzf, load the snippet and append its color argument:

```zsh
if [[ -r "$XDG_CONFIG_HOME/fzf/iris-nocturne.sh" ]]; then
  source "$XDG_CONFIG_HOME/fzf/iris-nocturne.sh"
  case " ${FZF_DEFAULT_OPTS-} " in
    *" $IRIS_NOCTURNE_FZF_COLORS "*) ;;
    *) export FZF_DEFAULT_OPTS="${FZF_DEFAULT_OPTS:+$FZF_DEFAULT_OPTS }$IRIS_NOCTURNE_FZF_COLORS" ;;
  esac
fi
```

After loading fzf-tab, append the same argument while preserving existing flags:

```zsh
if (( ${+functions[fzf-tab-complete]} )) && [[ -n ${IRIS_NOCTURNE_FZF_COLORS-} ]]; then
  typeset -a _iris_fzf_tab_flags
  zstyle -a ':fzf-tab:complete' fzf-flags _iris_fzf_tab_flags
  if (( ! ${_iris_fzf_tab_flags[(Ie)$IRIS_NOCTURNE_FZF_COLORS]} )); then
    zstyle ':fzf-tab:*' fzf-flags "${_iris_fzf_tab_flags[@]}" "$IRIS_NOCTURNE_FZF_COLORS"
  fi
  unset _iris_fzf_tab_flags
fi
```

If your configuration defines more specific `fzf-flags` contexts, append the color
argument there too. These snippets do not change `use-fzf-default-opts` or
`FZF_DEFAULT_OPTS_FILE`; append only the color argument to keep other fzf options
out of completion. Put personal color overrides after theme loading.

Normal, preview, and gutter backgrounds inherit the terminal. The current row
uses `terminal_raised` (`#2F3768`) with `constant` (`#D2B5FF`) for its matched
characters. Other matches, the prompt and the pointer use `accent` (`#9DA9FF`).
Multi-select markers use bold `keyword`. The outer and preview borders use
`terminal_float_border` (`#5D6D9A`). The prompt separator keeps
`terminal_border` (`#6E6A92`). [FzfLua](../ports/neovim/README.md#fzflua)
shares the match and row colors.

`--color` styles the interface. To display colored input, the consumer also needs
`--ansi`, as in `fd --color always | fzf --ansi`; fzf-tab already enables it.
Preview content comes from its provider, such as bat. The adapter targets fzf
0.74.5; consult the installed `man fzf` for the option format.

## Zsh highlighting and autosuggestions

Source the styles after autosuggestions and fast-syntax-highlighting:

```zsh
[[ ! -r "$XDG_CONFIG_HOME/zsh/themes/iris-nocturne.zsh" ]] ||
  source "$XDG_CONFIG_HOME/zsh/themes/iris-nocturne.zsh"
```

The snippet updates `FAST_HIGHLIGHT_STYLES` for existing theme prefixes and
supplies an in-memory secondary theme for nested commands. It preserves the
theme name and writes no caches. Without the highlighting plugin, it sets only
the autosuggestion color.

Commands, built-ins, aliases, function calls, and subcommands share
`function_reference` (`#8F9FFF`), keeping commands such as `git diff` one color.
Reserved words use `keyword`; ordinary variables and arguments use the text
color; paths and options use `member`; autosuggestions use `subtle`. Directory
paths are underlined and errors are bold; other styles set only the foreground.

Classification follows the plugin's parser. Arithmetic numbers use the number
color; a numeric argument in an ordinary position remains an argument. Comment
handling follows your existing `interactivecomments` option.

## Verify and activate

Start a new shell to load the updated snippets. Clear inherited `NO_COLOR`
when inspecting colors. Normal use follows each consumer's color-disable
policy. See [visual review](validation.md#visual-review) for isolated checks.
