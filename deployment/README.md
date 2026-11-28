# Raspberry Pi installation and operation
No Pi, network, firewall, hostname, power, or Wi-Fi settings were changed or tested during development. These are deployment instructions, not a claim of hardware validation.

## Connected installation
Use Raspberry Pi OS with Python **3.11+**. Prefer a currently supported 64-bit OS when compatible with your Pi. Transfer and extract the source ZIP to `/opt/empowered-edge`. Install dependencies for this Pi, not for Windows:

```sh
sudo apt update
sudo apt install python3 python3-venv python3-pip unzip
sudo useradd --system --user-group --home-dir /var/lib/empowered-edge --create-home empowered
sudo install -d -o empowered -g empowered -m 700 /var/lib/empowered-edge
cd /opt/empowered-edge
sudo python3 -m venv .venv
sudo .venv/bin/python -m pip install -r requirements.txt
sudo -u empowered env EDGE_DATA_DIR=/var/lib/empowered-edge .venv/bin/python manage.py init-db
sudo -u empowered env EDGE_DATA_DIR=/var/lib/empowered-edge .venv/bin/python manage.py setup-admin
sudo -u empowered env EDGE_DATA_DIR=/var/lib/empowered-edge .venv/bin/python manage.py serve
```

If the empowered account already exists, reuse it and skip useradd. Keep source owned by the installing administrator and data writable only by the service account. The manual command binds 127.0.0.1:8080. On a Pi desktop, open http://127.0.0.1:8080. Ctrl+C stops it. `start-pi.sh` is a portable alternative for a user-owned checkout; run `sh start-pi.sh` after creating its .venv.

## Automatic startup
Copy `deployment/empowered-edge.service` to `/etc/systemd/system/`. Review source/data paths. It intentionally defaults to loopback. When a trusted LAN is ready, change EDGE_HOST to the Pi's private interface IP and have a stable address assignment arranged separately.

```sh
sudo cp deployment/empowered-edge.service /etc/systemd/system/empowered-edge.service
sudo systemctl daemon-reload
sudo systemctl enable --now empowered-edge
sudo systemctl status empowered-edge
journalctl -u empowered-edge -n 50
```

Clients on the same local network open `http://<Pi-private-IP>:8080`. Use `hostname -I` to inspect local addresses; pick the interface actually serving the learning network. Never assume empowered.local exists. Do not use router port forwarding or public tunnels. Firewall/hotspot/IP configuration is separate work. The website itself does not supply Wi-Fi.

## Fully offline installation
Runtime is offline; installation needs either internet or a compatible prepared bundle. On an internet-connected **matching Pi/OS/CPU/Python environment**, prepare:
```sh
python3 -m venv bundle-env
bundle-env/bin/python -m pip download --only-binary=:all: -r requirements.txt -d wheelhouse
```
If a binary wheel is unavailable, build it on that same compatible environment using `pip wheel -r requirements.txt -w wheelhouse`. This may require OS build tools on the preparation machine. Do not assume x86 Windows wheels work on ARM. Match Python major/minor, ABI, ARM architecture, and OS compatibility. MarkupSafe has architecture-specific wheels.

Copy the source ZIP and wheelhouse via USB to the offline Pi. Python, venv, and any OS packages must already be installed (or supplied through a separately prepared matching OS package repository/image).
```sh
python3 -m venv .venv
.venv/bin/python -m pip install --no-index --find-links=/path/to/wheelhouse -r requirements.txt
.venv/bin/python -m pip check
```
Run initialization, local admin setup, tests, and startup as above. Test the wheelhouse on a disconnected matching system before field deployment. The release does not contain dependency binaries.

## Upgrade
Stop service, take a private backup, transfer new source without replacing the configured data directory, install the new pinned requirements into the Pi environment, run init-db, then restart and check the library. Migrations preserve existing data. Rollback means restoring the previous source/dependencies and its backup into a fresh directory; do not point older code at a newer schema.

## Before community deployment
Verify the actual Pi's storage, temperature availability, startup after reboot, browser codecs, concurrent classroom load, power-loss recovery, and local-network access from target Android/Chromebook devices. None of these hardware-specific checks were possible on this Windows host.
