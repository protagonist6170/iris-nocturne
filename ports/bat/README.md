# bat

Install [iris-nocturne.tmTheme](iris-nocturne.tmTheme) under `themes/` in the directory shown by `bat --config-dir`.
After installation and on each update, rebuild the cache.

```sh
bat cache --build
```

Select `--theme="iris-nocturne"` in your bat configuration or use
`bat --theme=iris-nocturne` for a single invocation. The filename registers
the ID `iris-nocturne`. The display name inside the file is `Iris Nocturne`.
[delta](../delta/README.md) uses the same ID for its `syntax-theme`.

## Updates and removal

To switch back, restore your previous theme in bat. Remove the Iris file and rebuild the cache if you uninstall it.
