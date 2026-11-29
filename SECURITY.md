# Security Policy

EmpowerEd Engineering is committed to maintaining the security and integrity of EmpowerEd Edge.

## Supported Versions

| Version | Security Support |
| --- | --- |
| 0.1.x (latest release) | Supported |
| Earlier development versions | Not supported |

## Reporting a Vulnerability

Please report suspected security vulnerabilities privately through GitHub's private vulnerability reporting system:

https://github.com/EmpowerEd-Engineering/empowered-edge/security/advisories/new

Do not disclose sensitive vulnerability details through public GitHub issues.

When submitting a report, please include:

- A description of the suspected vulnerability.
- The affected software version.
- Steps to reproduce the issue.
- Potential security impact.
- Any relevant supporting information.

Do not include personal information, credentials, or private learner data.

## Response and Disclosure

We aim to acknowledge vulnerability reports within 14 calendar days.

Reported vulnerabilities will be reviewed, prioritized according to severity, and addressed through the project's maintenance process. We encourage coordinated disclosure to allow reasonable time for investigation and remediation.

Confirmed security fixes will be documented in applicable release notes and security advisories.

## Secure Operation

- Keep private data, configuration files, session keys, backups, and credentials out of source control and public release archives.
- Run the service under a dedicated non-root account on Raspberry Pi.
- Restrict network access to trusted local environments.
- Configure HTTPS before administrative use on untrusted or shared networks.
- Apply dependency updates through a reviewed and tested release process.
- Back up application data before installing updates.

## Security Commitment

EmpowerEd Edge is committed to continuous security improvement, responsible vulnerability disclosure, and transparent open-source development.
