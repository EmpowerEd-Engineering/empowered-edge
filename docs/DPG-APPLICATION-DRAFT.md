# Digital Public Goods Alliance application draft

Status: **do not submit**. Bracketed fields require owner-provided, publicly verifiable information after authorization.

## Solution

- **Name:** EmpowerEd Edge
- **Website:** `[public project URL after publication]`
- **Source code:** `[public repository URL after publication]`
- **License:** Proposed GNU Affero General Public License v3.0 only; not yet applied.
- **Primary SDG:** SDG 4 — Quality Education.

## Description

EmpowerEd Edge is an offline-capable local learning environment designed for shared devices and local networks. It provides locally stored learning resources, interactive activities, course paths, student profiles, teacher assignments, and progress/submission workflows. It is designed to run without a required cloud service and supports Raspberry Pi deployment.

## Indicator responses

### SDG relevance

The solution is designed to support access to quality learning materials where reliable internet access is limited. Supporting repository evidence: `README.md`, `ARCHITECTURE.md`, and `deployment/README.md`. Remaining evidence: target-user consultation, implementation examples, and outcome measurement.

### Open licensing

Unmet at draft time. `legal/PROPOSED-LICENSE-AGPL-3.0-only.txt` contains the proposed official license text but it has not been granted or included in any distributed package. Required evidence after approval: root `LICENSE`, public source repository, release tag, and ownership records.

### Clear ownership

Unmet at draft time. `COPYRIGHT.md` and `legal/AGPL-SCOPE.md` identify the proposed scope/exclusions. Required evidence: authorized owner sign-off, contributor agreements where applicable, and trademark policy.

### Platform independence

Partially met by evidence. The audited core uses Flask, SQLite, HTML/CSS/JavaScript, locally bundled runtime dependencies, and a Raspberry Pi systemd deployment example. No required cloud AI or external identity/analytics service was found. Restricted educational media is being separated from the public core preview.

### Documentation

Partially met by evidence. `README.md`, `ARCHITECTURE.md`, `BACKUP.md`, `OPEN-AND-EDIT.md`, `deployment/README.md`, `docs/RELEASE-PROCEDURE.md`, and `CONTENT-PACKS.md` document operation and boundaries. A public contribution and issue process is pending publication.

### Mechanism for extracting data

Partially met by evidence. Runtime data is stored in SQLite and JSON/flat-file sources; `manage.py backup`/`restore` exists. Required follow-up: a documented, supported export procedure for learner profiles, assignments, and submissions in a non-proprietary format.

### Privacy and applicable laws

Partially met by evidence. The architecture documents local storage and no cloud analytics; `PRIVACY.md` records current data categories and limitations. Required follow-up: reviewed operator notice, retention/deletion process, age/consent analysis, and jurisdiction-specific legal review.

### Standards and best practices

Partially met by evidence. Pinned dependencies, test suite, pre-release SBOM, content registry, and CI workflow are prepared. Required follow-up: public version control, CI results, vulnerability management, and formal accessibility testing.

### Do no harm

Partially met by evidence. There is no public learner-to-learner social layer in the audited core. Required follow-up: child-safety, teacher-upload, inappropriate-content, harassment-reporting, and incident-response policies.

## Attachments/evidence to publish before submitting

- Approved `LICENSE`, `COPYRIGHT.md`, `TRADEMARKS.md`, SBOM, and `THIRD_PARTY_NOTICES.md`.
- A verified clean-core release and reproducible build instructions.
- Security, privacy, data portability, accessibility, safeguarding, and governance evidence.
- A public issue tracker and security-reporting contact.

The DPGA application should not assert recognition, compliance, or independent accessibility certification unless those claims are independently verifiable.
