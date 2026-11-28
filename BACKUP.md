# Backup and restore
Always stop the server first (Ctrl+C on Windows; `sudo systemctl stop empowered-edge` on the Pi). The host lock rejects maintenance while the server is running. Keep a backup before upgrades.

## Windows
From the project folder:
```powershell
.\.venv\Scripts\python.exe manage.py backup backups\edge-2026-09-05.zip
.\.venv\Scripts\python.exe manage.py restore backups\edge-2026-09-05.zip --destination data-restored
$env:EDGE_DATA_DIR = Join-Path (Get-Location) 'data-restored'
.\.venv\Scripts\python.exe manage.py serve
```
The destination directory must not already exist. For permanent use, update config.json data_dir as well; environment changes above affect only the current shell.

## Raspberry Pi
With the service stopped:
```sh
cd /opt/empowered-edge
sudo -u empowered env EDGE_DATA_DIR=/var/lib/empowered-edge .venv/bin/python manage.py backup /var/lib/empowered-edge/edge-backup.zip
sudo -u empowered .venv/bin/python manage.py restore /var/lib/empowered-edge/edge-backup.zip --destination /var/lib/empowered-edge/restored
```
Update the service EDGE_DATA_DIR to `/var/lib/empowered-edge/restored`, then run `sudo systemctl daemon-reload` and `sudo systemctl start empowered-edge`. Keep the original directory until the restored library and downloads are verified.

A backup includes a SQLite snapshot, uploaded files, and a SHA-256 manifest. It includes the administrator hash and anonymous usage counts; it is private and must not enter the release ZIP. It excludes the cookie signing key. Restore revokes login sessions; the administrator password remains the same. New sessions use a newly generated key. Choose a new backup name each time; existing archives are not overwritten. Copy backups to separate storage after creation.

After restore: open the library, read a lesson, download an uploaded file, sign in, and compare resource/count totals. A damaged archive is rejected. If database integrity validation fails after extraction, keep the original installation and do not start the failed restored directory.

Backup and restore stream files using bounded buffers. Restore caps uncompressed input at 2 GiB for this version. Larger collections require a reviewed limit change and storage/runtime validation.
