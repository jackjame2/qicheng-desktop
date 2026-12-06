## Summary

<!-- Describe what this PR updates (product docs, MCP reference, release checksums, or CI checks). -->
<!-- Note: Community skills, connectors, themes, and companions belong in https://github.com/jackjame2/open-desktop-skills -->

## Type of Change

- [ ] Documentation / translation improvement (`README.md`, `README_CN.md`, `llms.txt`, `docs/`)
- [ ] Release verification checksum update
- [ ] Tooling / CI showcase firewall improvement

## Showcase & Isolation Checklist

- [ ] No duplicated `plugins/` or `registry/` files added here (community extensions belong in `jackjame2/open-desktop-skills`)
- [ ] All relative links and asset images resolve cleanly
- [ ] Verified SHA-256 checksum tables match across `README.md` and `README_CN.md`
- [ ] Zero private source code, binaries, symlinks, plaintext secrets, or personal PII included
- [ ] Ran `python tools/validate_plugins.py` locally and it exited with `0`
