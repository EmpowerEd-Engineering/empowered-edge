# Proposed release procedure

Status: internal preparation only. Do not publish until the public release checklist is approved.

## Build a clean-core preview

```powershell
.\.venv\Scripts\python.exe .\scripts\build_clean_core.py
```

The resulting `release-staging/empowered-edge-0.1.0-prelicense-core.zip` is intentionally not a public release. It excludes data, credentials, backups, branding, restricted media, simulations, and the proposed license text.

## Verify locally

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe .\scripts\validate_release.py .\release-staging\empowered-edge-0.1.0-prelicense-core.zip
```

## Authorized-public-release steps, later

1. Complete ownership and contributor review.
2. Move the approved AGPL text into `LICENSE` at the public repository root.
3. Add SPDX headers/REUSE declarations for verified first-party files.
4. Regenerate SBOM and third-party notices from the exact locked dependency environment.
5. Build, install, and test the release independently on Windows and Raspberry Pi.
6. Commit meaningful history, tag the version, publish approved release notes and hashes, then update the website with real URLs.
