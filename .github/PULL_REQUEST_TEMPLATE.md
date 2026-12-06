## Summary

<!-- Describe what this PR adds or updates (new plugin, documentation fix, or registry improvement). -->

## Type of Change

- [ ] New community plugin (`plugins/<id>/` + `registry/plugins.json`)
- [ ] Update to an existing plugin
- [ ] Documentation / translation improvement
- [ ] Tooling / CI improvement

## Plugin Submission Checklist *(required for plugin PRs)*

- [ ] Folder path `plugins/<id>/` matches `qidi-plugin.json` `"id"` (`^[a-z0-9][a-z0-9.-]{0,63}$`, no `..`)
- [ ] `qidi-plugin.json` strictly conforms to `schema: 1` (`docs/PLUGIN_DEVELOPMENT.md`) with zero unknown fields
- [ ] `plugins/<id>/README.md` documents features, safety notes, and install steps (`Settings → Plugins → Install`)
- [ ] `registry/plugins.json` entry is added/updated and matches the manifest exactly
- [ ] Zero embedded secrets, API keys, PII, symlinks, external companion CDNs, or binary executables
- [ ] Ran `python3 tools/validate_plugins.py` locally and it exited with `0`
