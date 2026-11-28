# Release procedure

Status: v0.1.0 public-source release procedure.

## Build a clean-core source archive

```powershell
.\.venv\Scripts\python.exe .\scripts\build_clean_core.py
```

The resulting `dist/empowered-edge-0.1.0-source.zip` is a public source archive. It includes the active license and excludes data, credentials, backups, branding assets, restricted media, simulations, and rights-uncertain content.

## Verify locally

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe .\scripts\validate_release.py .\dist\empowered-edge-0.1.0-source.zip
```

## Release controls

1. Preserve the `LICENSE`, `LICENSES/`, `COPYRIGHT.md`, content registry, and third-party notices in every public source distribution.
2. Regenerate the SBOM and dependency-audit evidence when changing the locked environment.
3. Test a fresh install on each supported operating system before claiming support for that operating system.
4. Tag the version, publish release notes and archive hashes, then update public links only after the release is visible.
