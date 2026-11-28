# Release execution status

Last updated: 2026-11-28

## Completed locally for v0.1.0

- Private source/data backup created and retained outside release packages.
- Clean-core archive builds and validates without private data, branding assets, third-party simulations/media, or rights-uncertain material.
- The public archive contains the active AGPL-3.0-only license and separately licensed original documentation/content notices.
- Application tests passed in local shards; packaging, JSON/SPDX parsing, Python compilation, Bandit static analysis, and dependency consistency checks passed.
- Public-facing documents, SBOM, content registry, CI workflow, issue/PR templates, citation record, and hardware-status documents are included.

## External follow-up after publication

1. CI dependency-audit result for the exact public commit; the local `pip-audit` command did not complete in this environment.
2. Raspberry Pi hardware validation for this release; no such validation claim is made.
3. Contributor records for future contributors and continuing review of non-Gabriel third-party content.
4. Exact public security-reporting contact, governance contacts, and operator privacy/safeguarding policy.

## Not represented by this release

- No claim of DPGA recognition, OpenSSF badge, OSHWA certification, WCAG certification, or Zenodo software-release DOI is made.
- No restricted media, simulations, illustration-library assets, private data, or Raspberry Pi image is included.
