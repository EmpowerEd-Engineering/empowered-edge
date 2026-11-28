from contextlib import closing
"""Exclusive host lock and verified, portable backups. Backups are private."""
import contextlib
import hashlib
import json
import os
import shutil
from pathlib import Path
import sqlite3
import zipfile


@contextlib.contextmanager
def host_lock(data):
    data = Path(data)
    data.mkdir(parents=True, exist_ok=True)
    handle = (data / '.host.lock').open('a+b')
    try:
        handle.seek(0)
        if handle.read(1) == b'':
            handle.write(b'0')
            handle.flush()
        handle.seek(0)
        if os.name == 'nt':
            import msvcrt
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        handle.close()
        raise RuntimeError('Stop the running Edge server or maintenance command before continuing.')
    try:
        yield
    finally:
        handle.close()


def backup(data, destination):
    data, destination = Path(data), Path(destination)
    if destination.exists():
        raise ValueError('Backup destination already exists. Choose a new filename.')
    snapshot = data / 'backup-snapshot.sqlite3'
    try:
        with closing(sqlite3.connect(data / 'edge.sqlite3')) as source, source:
            with closing(sqlite3.connect(snapshot)) as target, target:
                source.backup(target)
        contents = {'edge.sqlite3': snapshot}
        for path in sorted((data / 'uploads').iterdir()):
            if path.is_file() and not path.is_symlink():
                contents['uploads/' + path.name] = path
        manifest = {}
        for name,path in contents.items():
            with path.open('rb') as stream:
                manifest[name] = hashlib.file_digest(stream, 'sha256').hexdigest()
        destination.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(destination, 'x', zipfile.ZIP_DEFLATED) as archive:
            for name,value in contents.items():
                archive.write(value,name)
            archive.writestr('manifest.json', json.dumps({'version':1,'sha256':manifest},indent=2))
    finally:
        snapshot.unlink(missing_ok=True)


def restore(archive_path, destination):
    """Restore only to a new directory; never overwrite a working installation."""
    destination = Path(destination)
    if destination.exists():
        raise ValueError('Restore requires a new, nonexistent data directory.')
    with zipfile.ZipFile(archive_path) as archive:
        infos = archive.infolist()
        names = [i.filename for i in infos]
        if len(names) != len(set(names)) or sum(i.file_size for i in infos) > 2 * 1024**3:
            raise ValueError('Duplicate entries or backup larger than 2 GiB.')
        manifest = json.loads(archive.read('manifest.json'))
        if manifest.get('version') != 1:
            raise ValueError('Unsupported backup format.')
        expected = manifest['sha256']
        if set(names) != set(expected) | {'manifest.json'} or 'edge.sqlite3' not in expected:
            raise ValueError('Backup manifest does not match files.')
        import re
        for name in expected:
            if name != 'edge.sqlite3' and not re.fullmatch(r'uploads/[a-f0-9]{32}\.(txt|pdf|mp3|mp4)', name):
                raise ValueError('Unsafe backup path.')
        # Validate all hashes before creating the destination.
        for name,digest in expected.items():
            with archive.open(name) as stream:
                if hashlib.file_digest(stream, 'sha256').hexdigest() != digest:
                    raise ValueError('Backup checksum mismatch.')
        destination.mkdir(parents=True)
        (destination / 'uploads').mkdir()
        for name in expected:
            with archive.open(name) as source, (destination / name).open('wb') as target:
                shutil.copyfileobj(source, target, length=1024*1024)
    with closing(sqlite3.connect(destination / 'edge.sqlite3')) as db, db:
        if db.execute('PRAGMA integrity_check').fetchone()[0] != 'ok':
            raise ValueError('Restored database integrity check failed; do not use this directory.')
        db.execute('DELETE FROM auth_sessions')
        files = [r[0] for r in db.execute('SELECT filename FROM resources WHERE filename IS NOT NULL')]
        if any('uploads/' + filename not in expected for filename in files):
            raise ValueError('Backup is missing a referenced upload.')
