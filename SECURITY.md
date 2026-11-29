# Security Policy

## Supported Versions

Security maintenance currently focuses on the latest published version of EmpowerEd Edge.

| Version | Supported |
| ------- | --------- |
| 0.1.0   | Yes       |

## Reporting a Vulnerability

EmpowerEd Edge supports confidential vulnerability reporting through GitHub's private vulnerability reporting system.

To report a suspected vulnerability:

1. Navigate to the repository's Security tab.
2. Select Advisories.
3. Select Report a vulnerability.
4. Provide a description, reproduction steps, and potential impact.

https://github.com/EmpowerEd-Engineering/empowered-edge/security/advisories/new

Please do not disclose sensitive vulnerability details through public GitHub issues.

We aim to acknowledge vulnerability reports within 14 calendar days and coordinate responsible disclosure with reporters.

## Secure Operation

- Keep data/, config.json, session keys, backups, and teacher credentials out of source control and release archives.
- Run the service under a dedicated non-root account on Raspberry Pi.
- Preserve existing authentication, CSRF, upload-size, file-type, and path-validation controls.
- Apply dependency updates through a reviewed and tested release process.
- Restrict deployment to trusted local networks unless appropriate security protections have been configured.

## Security Commitment

EmpowerEd is committed to responsible disclosure, transparent security practices, and continuous improvement of EmpowerEd Edge.
