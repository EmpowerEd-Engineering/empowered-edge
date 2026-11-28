"""Package explicitly allowed source files, never the running data directory."""
import hashlib
import json
from pathlib import Path
import zipfile

root = Path(__file__).resolve().parent
allowed_dirs = {'edge','templates','static','content','locales','deployment','tests'}
allowed_root = {'README.md','ARCHITECTURE.md','BACKUP.md','VERIFICATION.md','RELEASE-MANIFEST.md','AGENTS.md','ILLUSTRATION-STYLE.md','FOLDER-GUIDE.md','requirements.txt','config.example.json','.gitignore','manage.py','start-windows.ps1','start-pi.sh','release.py','OPEN-AND-EDIT.md','Launch EmpowerEd Edge.cmd','Set Up Teacher Password.cmd'}
files = []
for path in root.rglob('*'):
    if not path.is_file() or path.is_symlink():
        continue
    rel = path.relative_to(root)
    if '__pycache__' in rel.parts or path.suffix == '.pyc':
        continue
    if (len(rel.parts)==1 and rel.name in allowed_root) or (len(rel.parts)>1 and rel.parts[0] in allowed_dirs and path.suffix in {'.py','.html','.css','.js','.json','.md','.service','.png','.ttf','.txt','.svg','.mp4','.vtt'}):
        files.append(path)
manifest = {p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files)}
destination = root / 'empowered-edge-0.1.0.zip'
with zipfile.ZipFile(destination,'w',zipfile.ZIP_DEFLATED) as archive:
    for p in sorted(files):
        archive.write(p,'EmpowerEd Edge/'+p.relative_to(root).as_posix())
    archive.writestr('EmpowerEd Edge/SHA256SUMS.json',json.dumps(manifest,indent=2))
print(destination)
