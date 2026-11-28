# Security policy — preparation draft

## Reporting a vulnerability

Do not file public details for a suspected vulnerability until a public reporting channel is announced. This project currently has no monitored public security contact.

Before release, publish a security contact, PGP or equivalent secure-reporting method, scope, supported versions, and target acknowledgement timeline. The proposed target is acknowledgement within 14 calendar days, but this is not yet an operational commitment.

## Current secure-operation guidance

- Keep `data/`, `config.json`, session keys, backups, and teacher credentials out of source control and release archives.
- Run the service under a dedicated non-root account on Raspberry Pi.
- Use the existing CSRF, authentication, upload-size, file-type, and path-validation controls.
- Apply dependency updates through a reviewed, tested release process.

No security certification or OpenSSF badge claim is made by this draft.
