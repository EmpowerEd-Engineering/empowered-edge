# Content-pack architecture

The public software core is designed to be installed and tested without bundled restricted educational media. Learning content is tracked separately because a software license does not override item-specific content licenses.

## Pack classes

| Class | Distribution status | Examples |
| --- | --- | --- |
| Core samples | Included with their stated original-content license | Original EmpowerEd lesson samples |
| Separately licensed | May be offered only with complete notice/permission | Manrope, Python reference, verified CC content |
| Restricted | Never part of an AGPL software grant | CC BY-NC / CC BY-NC-SA media and simulations |
| Quarantined | Not publicly distributed until rights are verified | Global Digital Library activity/questions |
| Local/private | Never part of a source package | Teacher uploads, learner data, local backups |

The live local deployment is preserved. “Quarantine” means exclusion from future public packages, not deletion from this device.

## Installation model

1. Install the clean software core.
2. Start it with a fresh local data directory.
3. Install only a reviewed content pack whose manifest and notices permit the intended use.
4. Record the pack version and checksum in the local deployment log.

The current app does not yet have a content-pack installer command; adding one would require separate functional design and testing. This preparation work therefore keeps the packaging boundary explicit without changing the classroom installation.
