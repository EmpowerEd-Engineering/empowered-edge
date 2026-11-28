# Architecture

## Request and data flow
Browser → local Waitress server → Flask routes → SQLite or generated-name uploads. No outbound network client exists in application code. Server-rendered HTML keeps memory and JavaScript requirements small; the small local script only marks submitting buttons busy. Forms and navigation work without JavaScript.

- `edge/__init__.py`: factory, routes, CSRF, local auth, validation, library and analytics.
- `edge/db.py`: schema migrations, FTS5 initialization/rebuild, parameterized fallback.
- `edge/services.py`: replaceable tutor protocol and device measurement service.
- `edge/maintenance.py`: exclusive host lock, consistent backup, verified fresh-directory restore.
- `manage.py`: production startup, initialization, local password setup/recovery, maintenance.
- `content/samples.json`: original seed lessons, source and license. Seeded once at schema v1; editing this file does not overwrite an existing library.
- `content/open-content-pack.json`: attributed OpenStax catalog cards. `manage.py import-open-content` imports them idempotently; full source PDFs remain a teacher-controlled upload because OpenStax requires attribution and the books can be large.
- `templates/`, `static/`, `locales/`: local UI assets and English catalog.
- Configurable persistent data: `edge.sqlite3`, WAL sidecars while active, `uploads/`, `session.key`, and a host lock file. These are never release files.

## SQLite
Schema version 1 creates resources, one administrator, daily anonymous events, server-side administrator token hashes, and a global sign-in throttle. Version 2 adds the event date index. Each migration batch is transactional and advances PRAGMA user_version. Newer unknown schemas fail closed. WAL and a 15-second busy timeout support a small single-server installation.

FTS5 is an optional rebuildable external-content index. Admin writes and reindexing share a transaction. Startup rebuilds it to reflect data written while fallback was active. Fallback tokenizes input and issues parameterized LIKE predicates. Search matches any query word; relevance ranking is available in FTS5, alphabetical ordering in fallback. This is a small-library foundation; large collections will need pagination, incremental indexing, and import tooling.

Resources carry title, subject, grade band, language, format, description, body, generated file identifier, source, and license. The schema supports locally uploaded resources; Kiwix/ZIM is **not implemented**. A future provider can expose a separate local catalog and viewer through an adapter, retaining source/license and distinguishing indexed text from metadata.

## Authentication and uploads
Admin provisioning is local CLI only. Passwords are hashed with Werkzeug scrypt; no shared credential is shipped. Signed HttpOnly/SameSite=Strict cookies contain an opaque administrator token. Only its SHA-256 hash is stored server-side; an absolute eight-hour expiry, logout, and password reset revoke access. Login clears the old cookie state. All POST requests check a random session CSRF token with constant-time comparison; templates escape user text and headers restrict scripts, framing, embedding, and form destinations.

Five unsuccessful sign-ins trigger a global five-minute cooldown, deliberately independent of student IP addresses. This simple mechanism can temporarily block a legitimate teacher during repeated abuse; host-side reset-admin recovers access. Restrict host access and keep the local network trusted. Physical host compromise is outside the app's protection.

Uploads: 30 MiB file limit, 32 MiB request limit, bounded form fields/part count, strict .txt/.pdf/.mp3/.mp4 allowlist, basic binary signatures, UTF-8/control-character validation for text, 100,000-character text limit. All stored names are random hex, outside static content; serving and deletion enforce resolved parent paths. PDF/TXT download as attachments with nosniff. MP3/MP4 are served with correct MIME types and byte-range support via Flask. No HTML/SVG/script uploads. Basic signatures are not complete file parsing or malware scanning; only trusted materials should be loaded. A crash between file and database changes can leave an orphan upload, but never execute it. Media is not transcoded.

Production startup uses Waitress, debugging disabled, four threads, bounded request sizes, and no proxy trust. The bundled systemd unit uses a non-root account, read-only system paths, and a restricted writable data directory. Default HTTP does not encrypt LAN traffic; HTTPS is a separate deployment concern. Session key permission is 0600 on POSIX; Windows administrators should limit the data folder ACL to the host account.

## Privacy and analytics
Events store only kind and UTC day. There are no IPs, user agents, search terms, questions, names, persistent learner IDs, or per-resource identifiers. A first browser cookie session adds one session event; repeat searches, views, and tutor requests count separately. Counts include admin use and are not unique people or Wi-Fi devices. Cookie clearing starts a new session. Events older than 90 days are pruned on new events, and dashboard counts are date-filtered. Question/search forms use POST so text is not embedded in URLs. No request-body logging is configured; any future proxy must preserve that policy.

Backups contain resource data, usage counts, and the administrator password hash. They omit the cookie signing key. Restore clears old authentication sessions and generates a new key at first startup. Treat backup ZIPs as private.

## Demo tutor and future inference
`TutorProvider.answer(question, db, fts, mode) -> {text, resources: [{id,title}]}` is the replaceable boundary. `DemoTutor` matches local text and returns excerpts, a Hint paragraph, or a Try paragraph. It has no model, no memory, no semantic reasoning, and does not fact-check uploads. A library miss returns an explicit limitation.

A future llama.cpp adapter can implement that contract and be injected into `app.extensions['tutor']`. It must use local inference, bounded context/time/resource limits, explicit provider labeling, and citations to local material. Model choice, quantization, and concurrency are deferred until Pi model, RAM, and storage are known. No inference binary, model weights, engine connector, or AI benchmark is included.

## Language and accessibility
English is the only supplied UI/content language. A local JSON catalog provides reusable UI text; page layouts and locale loading provide the extension point. The document reads lang/dir from the catalog. Resource language is independent of interface language. Logical CSS properties and auto-direction resource text prepare for Arabic/RTL; a future Arabic catalog requires human translation and a full RTL review before exposing a language switcher. No Arabic translation or RTL certification is claimed.

A locally bundled Manrope font with system fallback, semantic links/forms, associated labels, focus outlines, skip navigation, large primary touch targets, high-contrast colors, responsive grids, and no animation avoid costly client dependencies. Validate with actual target devices and assistive technology before broad deployment.

## Maintenance and limitations
A cross-platform process lock prevents serve and CLI maintenance from running simultaneously; stop the server before backup or password maintenance. Lock ownership releases when the process exits. Restore writes only into a nonexistent destination and verifies archive names/checksums before extraction; it never overwrites a live installation. SHA-256 detects accidental corruption, not malicious alteration by someone who can rewrite both files and manifest. Restore only trusted backups. Backup and restore stream file contents with bounded buffers. Restore has a 2 GiB uncompressed safety cap for this first version; raise it deliberately only after testing storage and runtime budgets for larger collections.

Future milestones: student profiles, bookmarks, progress, interactive activities, educator assignments, content synchronization, Kiwix/ZIM, full localization, real local AI, hotspot setup, Pi measurements and load testing. None are represented as working features.

Implementation references: [Flask security guidance](https://flask.palletsprojects.com/en/stable/web-security/) and [production deployment guidance](https://flask.palletsprojects.com/en/stable/deploying/). These informed the local session/header and production-server configuration.
