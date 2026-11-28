# Release manifest
EmpowerEd Edge 0.1.0 — portable source distribution.

- edge/: Flask application, local SQLite/search, tutor/status providers, maintenance.
- templates/: server-rendered HTML; static/: local CSS, vanilla JavaScript, supplied PNG branding, and Manrope TTF with OFL license.
- content/: seven original CC0 sample lessons with provenance.
- locales/: English JSON catalog; no other translation included.
- OPEN-AND-EDIT.md and double-click CMD launch/setup helpers: local user guide.
- manage.py, start-windows.ps1, start-pi.sh: local management and startup.
- deployment/: Raspberry Pi guide and non-root systemd example.
- tests/: meaningful Python unittest suite.
- requirements.txt: pinned runtime dependencies including transitive packages.
- config.example.json: portable non-secret defaults.
- README.md, ARCHITECTURE.md, BACKUP.md, VERIFICATION.md: operation and verification.
- .gitignore: excludes environments, persistent data, private config, and backups.
- release.py: reproducible allowlist-based packaging.
- SHA256SUMS.json: generated hash for every other packaged file.

Excluded: virtual environments, wheels, caches, session keys, passwords/hashes, config.json, SQLite databases, uploaded private content, logs, backups, and learner data. Each new installation initializes its own data and administrator credential. Install architecture-compatible dependencies on the destination.

Original sample text is dedicated under CC0-1.0. Source and license metadata is retained for every library item. Third-party uploads require appropriate permission and accurate source/license entries. Dependency licenses remain with their packages; no dependency code is bundled.
