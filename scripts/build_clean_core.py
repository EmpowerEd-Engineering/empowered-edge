"""Build a clean-core, *non-distributable* source-release preview.

This script deliberately excludes private data, trademarks/branding, bundled
third-party media, simulations, and unresolved educational content. It does
not grant a license and must not be used to publish a release until the owner
has approved licensing and ownership records.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import zipfile


ROOT = Path(__file__).resolve().parent.parent
VERSION = "0.1.0"
ALLOWED_DIRECTORIES = {
    ".github", "content-packs", "content", "deployment", "docs", "edge", "hardware",
    "locales", "sbom", "scripts", "static", "templates", "tests",
}
ALLOWED_ROOT_FILES = {
    ".gitattributes", ".gitignore", "AGENTS.md", "ARCHITECTURE.md", "BACKUP.md",
    "CHANGELOG.md", "CODE_OF_CONDUCT.md", "CONTRIBUTING.md", "CONTENT-PACKS.md",
    "COPYRIGHT.md", "FOLDER-GUIDE.md", "GOVERNANCE.md", "ILLUSTRATION-STYLE.md",
    "OPEN-AND-EDIT.md", "PRIVACY.md", "README.md", "RELEASE-MANIFEST.md",
    "ROADMAP.md", "SECURITY.md", "THIRD_PARTY_NOTICES.md", "TRADEMARKS.md",
    "VERIFICATION.md", "config.example.json", "manage.py", "release.py",
    "requirements.txt", "start-pi.sh", "start-windows.ps1",
    "Launch EmpowerEd Edge.cmd", "Set Up Teacher Password.cmd",
}
EXCLUDED_PREFIXES = {
    Path("static/brand"), Path("static/downloads"), Path("static/learning-media"),
    Path("content/simulations"),
}
EXCLUDED_FILES = {
    Path("content/open-content-pack.json"), Path("content/python-introduction.txt"),
    Path("content/python-license.txt"), Path("content/python-manifest.json"),
    Path("content/source-pack.json"), Path("content/SOURCE-PACK-LICENSES.md"),
}
ALLOWED_SUFFIXES = {".css", ".csv", ".html", ".js", ".json", ".md", ".py", ".service", ".sh", ".toml", ".txt", ".yml", ".yaml"}


def allowed(path: Path) -> bool:
    relative = path.relative_to(ROOT)
    if len(relative.parts) == 1:
        return relative.name in ALLOWED_ROOT_FILES
    if relative.parts[0] not in ALLOWED_DIRECTORIES:
        return False
    if relative in EXCLUDED_FILES or any(prefix in relative.parents or relative == prefix for prefix in EXCLUDED_PREFIXES):
        return False
    return relative.suffix in ALLOWED_SUFFIXES


def collect() -> list[Path]:
    files = [p for p in ROOT.iterdir() if p.is_file() and allowed(p)]
    for directory in ALLOWED_DIRECTORIES:
        source = ROOT / directory
        if source.exists():
            files.extend(p for p in source.rglob("*") if p.is_file() and not p.is_symlink() and allowed(p))
    return sorted(files)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a local clean-core release preview.")
    parser.add_argument("--output", type=Path, default=ROOT / "release-staging" / f"empowered-edge-{VERSION}-prelicense-core.zip")
    args = parser.parse_args()
    destination = args.output if args.output.is_absolute() else ROOT / args.output
    destination.parent.mkdir(parents=True, exist_ok=True)
    files = collect()
    manifest = {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    preview_notice = (
        "EmpowerEd Edge clean-core release preview\n\n"
        "NOT FOR PUBLIC DISTRIBUTION. No governing software license has been granted. "
        "This preview excludes private data, branding, third-party/restricted content, "
        "and proposed license text pending ownership and authorization.\n"
    )
    with zipfile.ZipFile(destination, "w", zipfile.ZIP_DEFLATED) as archive:
        for source in files:
            archive.write(source, "EmpowerEd Edge/" + source.relative_to(ROOT).as_posix())
        archive.writestr("EmpowerEd Edge/RELEASE-PREVIEW.md", preview_notice)
        archive.writestr("EmpowerEd Edge/SHA256SUMS.json", json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(destination)
    print(f"Included {len(files)} files; excluded content is documented in CONTENT-PACKS.md.")


if __name__ == "__main__":
    main()
