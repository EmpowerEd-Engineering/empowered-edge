# OpenSSF Best Practices Passing assessment

Assessment date: 2026-11-28. This is an honest pre-release assessment against the [Passing criteria](https://www.bestpractices.dev/en/criteria/0), not a badge claim.

| Area | Status | Evidence / gap |
| --- | --- | --- |
| Project description | Partially met | README describes the local offline-learning platform; a future public project site must describe obtain/feedback/contribution paths. |
| FLOSS license in standard location | Unmet | AGPL is proposed only and intentionally excluded from packages until authorized. |
| Basic/reference docs | Partially met | README, architecture, deployment, backup, verification, and this preparation material exist. |
| Public VCS repository and history | Unmet | Local Git has no commits/remotes; publishing needs explicit approval. |
| Unique version and release notes | Partially met | Current package is 0.1.0 and `CHANGELOG.md` is prepared; tags/releases are absent. |
| Searchable issue/discussion process | Unmet | Requires a public issue tracker and maintained workflow. |
| Vulnerability reporting | Partially met | `SECURITY.md` is drafted, but no operational public/private contact exists. |
| Automated tests | Met locally | Python unittest suite exists and is documented; full CI publication is pending. |
| CI | Prepared, unverified | GitHub Actions workflow is staged but cannot run until an authorized GitHub repository exists. |
| Static analysis | Prepared | CI uses `compileall`; further linting is recommended. |
| Dependency vulnerability scanning | Prepared, unverified | CI uses `pip-audit`; results cannot be claimed until it runs in an authorized repository. |
| Secret detection | Prepared | Local release validator scans the candidate package for common secret-file paths; use a dedicated scanner in public CI. |
| Secure configuration | Partially met | Pinned dependencies, CSRF/session controls, non-root service guidance, and secret exclusions exist. |
| Release integrity | Prepared | Packaging uses an allowlist and SHA-256 manifest; signing and independent release verification are still pending. |

## Passing-level blockers

1. Authorized public, version-controlled repository with interim history and a public URL.
2. Authorized OSI-approved software license placed in the public repository.
3. Public issue/discussion and vulnerability-reporting channels with demonstrated response practice.
4. CI and security scans executed publicly and retained as evidence.
