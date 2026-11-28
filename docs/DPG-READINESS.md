# Digital Public Goods Alliance readiness assessment

Assessment date: 2026-11-28. Status: **public-release evidence prepared; not an application and not a recognition claim**.

The [DPG Standard](https://www.digitalpublicgoods.net/standard) has nine indicators. This assessment addresses the core software and distinguishes verified evidence from work still required.

| Indicator | Status | Evidence / remaining work |
| --- | --- | --- |
| 1. SDG relevance | Partially evidenced | The offline learning-library, teacher workspace, local learner profiles, and Raspberry Pi deployment support a plausible SDG 4: Quality Education case. A public problem statement, target-population evidence, and monitored outcomes are still needed. |
| 2. Open licensing | Evidenced for software | The public clean-core software is AGPL-3.0-only. Original documentation and original educational samples have separate CC licenses; optional content remains separately licensed or excluded. |
| 3. Clear ownership | Partially evidenced | `COPYRIGHT.md` identifies Gabriel Robertson as copyright holder for original contributions and EmpowerEd as institutional steward. Ongoing contributor records and third-party-content review remain necessary. |
| 4. Platform independence | Partially evidenced | The app is local Flask/SQLite/HTML/CSS/JS and Raspberry-Pi capable, with no external AI/cloud service found. Restricted optional media must stay separable from the core. |
| 5. Documentation | Partially evidenced | Architecture, deployment, backup, installation, contribution, security, and operational guides are published. Raspberry Pi hardware validation and local-operator playbooks remain needed. |
| 6. Data extraction | Partially evidenced | SQLite data and JSON source files use non-proprietary formats; backup/restore exists. A documented supported export for learner/teacher records is still needed. |
| 7. Privacy & applicable laws | Partially evidenced | Local-only design and no cloud analytics are documented. A reviewed operator privacy notice, retention plan, consent analysis, and deletion/export workflow remain required. |
| 8. Standards & best practices | Partially evidenced | Pinned dependencies, automated tests, a public SBOM, CI, local configuration, and public version control are provided. Ongoing patch process and accessibility verification remain required. |
| 9A. Data privacy & security | Partially evidenced | CSRF, local sessions, password hashing, upload/path validation, and non-root deployment guidance are present. A public security contact, threat model, dependency scanning evidence, and operations monitoring are pending. |
| 9B. Inappropriate & illegal content | Partially evidenced | Teacher uploads are local, but an operator content policy and reporting/escalation procedure are absent. |
| 9C. Protection from harassment | Partially evidenced | No public learner-to-learner social feature was found. Teacher feedback and uploaded materials still need safeguarding and reporting guidance. |

## Draft application evidence map

- **Solution name:** EmpowerEd Edge
- **SDG:** SDG 4 — Quality Education
- **Core solution:** an offline-capable local learning environment for shared devices and local networks.
- **Source evidence when authorized:** public repository URL, tagged release, `LICENSE`, `COPYRIGHT.md`, `THIRD_PARTY_NOTICES.md`, SBOM, release provenance, and issue/security contacts.
- **Privacy evidence when authorized:** reviewed `PRIVACY.md`, data flow, export/deletion guide, and operator policy.
- **Do-no-harm evidence when authorized:** child-safety/content governance policy, security reporting process, and accessibility assessment.

Do not submit this draft until all “Unmet” indicators have verifiable public evidence.
