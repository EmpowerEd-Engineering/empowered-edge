"""Validate that a clean-core preview has no obvious private or restricted paths."""
from __future__ import annotations

import json
from pathlib import Path
import sys
import zipfile


FORBIDDEN_FRAGMENTS = (
    "/data/", "/uploads/", "/backups/", "config.json", ".env", "session.key",
    "edge.sqlite3", "/static/brand/", "/static/downloads/", "/static/learning-media/",
    "/content/simulations/", "source-pack.json", "python-license.txt",
)


def main(path: str) -> int:
    archive_path = Path(path)
    if not archive_path.is_file():
        print(f"Missing archive: {archive_path}", file=sys.stderr)
        return 2
    with zipfile.ZipFile(archive_path) as archive:
        names = archive.namelist()
        bad = [name for name in names if any(fragment in name.lower() for fragment in FORBIDDEN_FRAGMENTS)]
        manifest_name = next((name for name in names if name.endswith("SHA256SUMS.json")), None)
        if not manifest_name:
            bad.append("missing SHA256SUMS.json")
        else:
            try:
                json.loads(archive.read(manifest_name))
            except json.JSONDecodeError:
                bad.append("invalid SHA256SUMS.json")
    if bad:
        print("Release preview validation failed:")
        print("\n".join(f"- {item}" for item in bad))
        return 1
    print(f"Release preview validated: {archive_path.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]) if len(sys.argv) == 2 else 2)
