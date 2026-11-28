from contextlib import closing
"""Local host administration; no default credentials and no network setup."""
import argparse
import getpass
import json
import os
from pathlib import Path
import secrets

from werkzeug.security import generate_password_hash
from edge import ROOT, create_app
from edge.db import connect
from edge.maintenance import backup, host_lock, restore


def data_path():
    config_path = Path(os.environ.get('EDGE_CONFIG', ROOT / 'config.json'))
    cfg = json.loads(config_path.read_text(encoding='utf-8')) if config_path.exists() else {}
    path = Path(os.environ.get('EDGE_DATA_DIR', cfg.get('data_dir','data'))).expanduser()
    return path.resolve() if path.is_absolute() else (ROOT / path).resolve()


def main():
    parser = argparse.ArgumentParser(description='EmpowerEd Edge host tools')
    parser.add_argument('command', choices=['serve','init-db','setup-admin','reset-admin','import-open-content','backup','restore'])
    parser.add_argument('path', nargs='?', help='Backup ZIP or a backup ZIP to restore')
    parser.add_argument('--open', action='store_true', help='Open the local browser when serving')
    parser.add_argument('--destination', help='New data directory for restore')
    args = parser.parse_args()
    if args.command == 'restore':
        if not args.path or not args.destination:
            parser.error('restore requires a ZIP path and --destination NEW_DIRECTORY')
        restore(args.path, args.destination)
        print('Restored. Point EDGE_DATA_DIR at the new directory. Existing sessions were revoked.')
        return
    with host_lock(data_path()):
        app = create_app()
        data = app.config['DATA_DIR']
        if args.command == 'import-open-content':
            cards = json.loads((ROOT / 'content' / 'open-content-pack.json').read_text(encoding='utf-8'))
            with connect(app.config['DATABASE']) as db:
                added = 0
                for card in cards:
                    if not db.execute('SELECT 1 FROM resources WHERE title=?', (card['title'],)).fetchone():
                        db.execute('INSERT INTO resources(title,subject,grade,language,description,source,license,body,filename,format) VALUES (:title,:subject,:grade,:language,:description,:source,:license,:body,NULL,:format)', card)
                        added += 1
            print(f'Imported {added} open-content catalog cards. Download and upload the licensed files separately through Teacher space.')
        elif args.command in ('setup-admin','reset-admin'):
            with closing(connect(app.config['DATABASE'])) as db, db:
                exists = db.execute('SELECT 1 FROM admin').fetchone()
                if exists and args.command == 'setup-admin':
                    raise ValueError('Administrator exists. Use reset-admin for deliberate local recovery.')
                password = getpass.getpass('New administrator password (8–256 characters): ')
                if not 8 <= len(password) <= 256:
                    raise ValueError('Password must contain 8–256 characters.')
                if password != getpass.getpass('Confirm password: '):
                    raise ValueError('Passwords did not match.')
                db.execute('INSERT INTO admin VALUES (1,?) ON CONFLICT(id) DO UPDATE SET password_hash=excluded.password_hash', (generate_password_hash(password, method='scrypt'),))
                db.execute('DELETE FROM auth_sessions')
                db.execute('UPDATE login_limit SET failures=0,locked_until=0 WHERE id=1')
            print('Administrator password set; existing administrator sessions revoked.')
        elif args.command == 'init-db':
            print('Database ready. Existing resources and records preserved.')
        elif args.command == 'backup':
            if not args.path:
                parser.error('backup requires a destination ZIP path')
            backup(data, args.path)
            print('Backup written. Treat it as private: it includes the administrator hash and usage counts.')
        elif args.command == 'serve':
            from waitress import serve
            host,port = app.config['HOST'],app.config['PORT']
            print(f'EmpowerEd Edge · {app.config["DEVICE_ID"]} · http://{host}:{port}', flush=True)
            if args.open:
                import threading, webbrowser
                threading.Timer(1.5, lambda: webbrowser.open(f'http://{host}:{port}')).start()
            serve(app, host=host, port=port, threads=4, max_request_body_size=32*1024*1024, clear_untrusted_proxy_headers=True)


if __name__ == '__main__':
    try:
        main()
    except (ValueError, RuntimeError) as error:
        raise SystemExit(str(error))
