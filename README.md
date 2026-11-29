# EmpowerEd Edge
EmpowerEd Edge is an open-source, offline-first educational platform developed by EmpowerEd Labs to expand access to learning in underserved and disconnected communities.

Designed for low-energy computing environments, EmpowerEd Edge provides locally hosted educational resources, interactive lessons, learning tools, and educator capabilities without requiring continuous internet connectivity.

Built with Python, Flask, SQLite, HTML, CSS, and vanilla JavaScript. No cloud accounts or outside internet are needed after installation.

## On this prepared computer
Double-click **Launch EmpowerEd Edge.cmd** in this folder. See [OPEN-AND-EDIT.md](OPEN-AND-EDIT.md) for opening, testing, and making changes.

## First launch on a new Windows computer
Install **64-bit Python 3.11 or newer** from python.org (tested here with Python 3.12.14 on Windows). Extract the release ZIP, open PowerShell in the extracted `EmpowerEd Edge` folder, and run:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item config.example.json config.json
.\.venv\Scripts\python.exe manage.py init-db
.\.venv\Scripts\python.exe manage.py setup-admin
.\.venv\Scripts\python.exe manage.py serve
```

Choose your own 8–256 character administrator password when prompted; nothing is echoed. There is no default password. Setup is available only through the local command line. Open **http://127.0.0.1:8080** on this computer. Stop the server with Ctrl+C. For subsequent launches use `.\start-windows.ps1`, or the final Python command above if local PowerShell script policy blocks the script. No policy changes are required.

Students can use the app before admin setup. To set or recover a password later, stop the server and run `setup-admin` or `reset-admin`, then restart. Reset revokes existing admin sessions.

## What works
- Learning hub at `/learn`: six project workshops covering information checking, learning plans, everyday budget arithmetic, HTML webpage creation, storyboarding, and coding sequences. Two essentials workshops have Arabic starter translations and right-to-left content. The site-wide navigation is still English.
- Workshop projects can be explicitly saved in browser storage, downloaded as JSON, and reopened in the matching workshop and language. HTML pages and readable storyboards/plans can also be downloaded. Browser drafts are visible to anyone sharing that browser and are not included in Edge server backups. No student accounts or teacher gradebook are implemented.
- Official Python introductory tutorial installed as an offline text reference at `/reference/python`, with PSF attribution, full license, and file hashes in `content/python-manifest.json`. This is reading material; there is no browser Python interpreter. Navigation and HTML formatting were removed from the official document.
- Teacher learning guide at `/admin/learning-guide`, available after teacher login, describes local adaptation and researched sources that are not yet installed. Workshop and Python reference text are included in local search.
- Embedded interactive lessons: water state explorer, fraction shading model, and three-question practice in each of the seven original lessons. Answers include hints, retries, explanations, and a completion review. Select **Explore**, **Practice**, or **Read lesson** inside each lesson. Practice progress lasts only while that page is open; it is not a saved student record. These are original sample activities, not imported Khan Academy content.
- Map activity: **A map is a way of seeing** includes a local SVG neighborhood map with a key, north arrow, landmarks, grid overlay, route tracing, and a map-distance question. It uses no map tiles, live location, or external service.
- Flagship course vertical slice at `/course/electricity-circuits`: a concept path from charge to sensors plus the interactive **Why can a bird sit on a power line?** lesson. It follows prediction → measurement → discovery → explanation → transfer → reflection. Its circuit is a conceptual safety-labeled model, not electrical guidance. Completion is stored in this browser only; there is no student gradebook yet.
- Student home, Learn, subject/grade/language/format library filters, seven original English lessons, resource viewing.
- SQLite FTS5 local word search, with a basic SQL text fallback when unavailable. Index includes titles, descriptions, subjects, lessons, and UTF-8 uploaded text. Up to 60 results; FTS5 matches words, fallback matches substrings.
- Demo Tutor Mode: question + explanation/hint/practice prompt + link to the matching local lesson. It uses rule matching and prepared excerpts. **No language model is running.** One exchange is displayed at a time; there is no persistent conversation memory.
- Open-content starter catalog: `content/open-content-pack.json` records two OpenStax textbooks with source URLs and CC BY-NC-SA 4.0 terms. Run `manage.py import-open-content` to add the catalog cards. Downloading and uploading the full PDFs is a deliberate teacher action so the device owner can confirm storage and preserve the original OpenStax attribution.
- Teacher login, create/edit/delete resources, local file uploads, and 90-day anonymous usage counts.
- TXT reading, PDF download, MP3 audio and MP4 video controls. Media playback requires browser-compatible codecs. No PDF extraction, video transcription, streaming transcoding, or embedded PDF viewer.
- Device ID, application uptime, host filesystem space, and a Linux thermal sensor when available. Unsupported measurements explicitly say unavailable.
- Versioned schema initialization, safe offline maintenance lock, backup and restore, production Waitress server.

## Offline operation
The host must stay powered on and clients must have a working local connection. The website does not create Wi-Fi. It does not need outside internet, cellular service, CDNs, remote fonts, analytics, cloud authentication, or AI APIs. Installation downloads dependencies; later execution uses only local source, assets, content, and data. This is a local-server app, not a service-worker cache: clients cannot use it when disconnected from the host.

## Local-network access, later
Current default binding is loopback-only. No network or hardware settings were changed in development. When you intentionally deploy on a trusted local network, set `EDGE_HOST` to the host's **specific private LAN IPv4 address**. A client on that same network opens `http://<host-private-IP>:8080`. Find the host address with `ipconfig` on Windows or `hostname -I` on the Pi, choosing the address for your local interface. Do not use 127.0.0.1 on client devices; it refers to the client itself.

Any firewall allowance should be limited to the local subnet. Do not forward ports, create a public tunnel, or expose this app publicly. A custom hostname requires separate DNS/mDNS configuration. Wi-Fi hotspot provisioning is a separate deployment milestone. HTTP on a trusted isolated LAN is the initial configuration; it does not encrypt traffic. An untrusted/shared network needs separately configured HTTPS and `secure_cookie: true` before administrator use.

## Configuration
Copy `config.example.json` to `config.json`. Relative data paths resolve against the project root, regardless of terminal directory. Environment variables override JSON:
- `EDGE_CONFIG`: path to JSON configuration (default: project's config.json).
- `EDGE_DEVICE_ID`: default EDGE-001.
- `EDGE_DATA_DIR`: persistent directory (default: project/data).
- `EDGE_HOST`: default 127.0.0.1; choose a specific private address for LAN use.
- `EDGE_PORT`: default 8080.
- JSON `secure_cookie`: false for local HTTP; true requires HTTPS.
- JSON `force_search_fallback`: exercises the non-FTS implementation.

Back up the data directory before upgrading. `init-db` and startup apply versioned migrations without deleting existing resources. A database from a newer application version is rejected.

## Transfer to Raspberry Pi
Copy the portable release ZIP by USB or another local transfer method. Extract it on the Pi, then **create a new Pi virtual environment** and install the pinned requirements for the Pi's OS, Python version, and CPU architecture. Never copy the Windows virtual environment. See [deployment/README.md](deployment/README.md) for exact install/start/systemd instructions and a dependency-bundle recipe for an offline Pi.

Source transfer starts a fresh device. To transfer existing library uploads and counts, also make a private backup, restore it into a new Pi data directory, and point `EDGE_DATA_DIR` to it. Backups contain the administrator password hash and should not be distributed as a release.

## Verification
```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```
On Pi/Linux, substitute `.venv/bin/python`.

Automated software checks are performed through [GitHub Actions](https://github.com/EmpowerEd-Engineering/empowered-edge/actions).

Preliminary hardware testing has been conducted on the EmpowerEd Edge prototype, including thermal endurance, power delivery, and local network reliability. Hardware validation of the v0.1.0 public software release is pending.

Preliminary technical research is publicly available through [EmpowerEd's inaugural technical research collection](https://doi.org/10.5281/zenodo.24622709).

## Documentation
- [ARCHITECTURE.md](ARCHITECTURE.md): modules, security, data, tutor extension interface, localization and milestones.
- [BACKUP.md](BACKUP.md): backup/restore commands.
- [deployment/README.md](deployment/README.md): Windows/Pi delivery and offline installation.
- [RELEASE-MANIFEST.md](RELEASE-MANIFEST.md): distribution contents and exclusions.

## Community and Contributions

EmpowerEd Edge welcomes bug reports, feature requests, documentation improvements, and software contributions.

- [Download the latest release](https://github.com/EmpowerEd-Engineering/empowered-edge/releases)
- [Report bugs or request features](https://github.com/EmpowerEd-Engineering/empowered-edge/issues)
- [Contribution guidelines](CONTRIBUTING.md)
- [Code of conduct](CODE_OF_CONDUCT.md)
- [Security policy and vulnerability reporting](SECURITY.md)

Contributors should review the contribution guidelines before submitting pull requests.

## Licensing

EmpowerEd Edge v0.1.0 software is licensed under the [GNU Affero General Public License v3.0 only](LICENSE). Original documentation is [CC BY 4.0](LICENSES/CC-BY-4.0.txt), and the original lesson samples in `content/samples.json` are [CC BY-NC-SA 4.0](LICENSES/CC-BY-NC-SA-4.0.txt). See [COPYRIGHT.md](COPYRIGHT.md), [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md), and [CONTENT-PACKS.md](CONTENT-PACKS.md) before redistributing optional content. EmpowerEd names and logos are not licensed by the software license.

Brand blue **#2c8bf6** and logo/banner assets were supplied by the owner. Editable CSS variables live in static/style.css. The smoother Manrope variable font is bundled locally under its SIL Open Font License; see static/fonts/OFL.txt. Source: https://github.com/google/fonts/tree/main/ofl/manrope. Supporting neutral colors remain adjustable.
