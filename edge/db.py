"""Versioned, transactional SQLite migrations and bounded local search."""
import json
import re
import sqlite3
from pathlib import Path

SCHEMA_VERSION = 4


def connect(path):
    db = sqlite3.connect(path, timeout=15)
    db.row_factory = sqlite3.Row
    db.execute('PRAGMA foreign_keys=ON')
    db.execute('PRAGMA busy_timeout=15000')
    return db


def initialize(path, fallback=False):
    db = connect(path)
    db.execute('PRAGMA journal_mode=WAL')
    version = db.execute('PRAGMA user_version').fetchone()[0]
    if version > SCHEMA_VERSION:
        db.close()
        raise RuntimeError('Database is newer than this application. Upgrade the application.')
    with db:
        if version < 1:
            db.execute('CREATE TABLE resources (id INTEGER PRIMARY KEY, title TEXT NOT NULL, subject TEXT NOT NULL, grade TEXT NOT NULL, language TEXT NOT NULL, format TEXT NOT NULL, description TEXT NOT NULL, body TEXT NOT NULL DEFAULT "", filename TEXT, source TEXT NOT NULL, license TEXT NOT NULL)')
            db.execute('CREATE TABLE admin (id INTEGER PRIMARY KEY CHECK(id=1), password_hash TEXT NOT NULL)')
            db.execute('CREATE TABLE events (id INTEGER PRIMARY KEY, kind TEXT NOT NULL, day TEXT NOT NULL)')
            db.execute('CREATE TABLE auth_sessions (token_hash TEXT PRIMARY KEY, expires REAL NOT NULL)')
            db.execute('CREATE TABLE login_limit (id INTEGER PRIMARY KEY CHECK(id=1), failures INTEGER NOT NULL, locked_until REAL NOT NULL)')
            db.execute('INSERT INTO login_limit VALUES (1,0,0)')
            samples = json.loads((Path(__file__).parent.parent / 'content' / 'samples.json').read_text(encoding='utf-8'))
            for item in samples:
                db.execute('INSERT INTO resources (title,subject,grade,language,format,description,body,source,license) VALUES (:title,:subject,:grade,:language,:format,:description,:body,:source,:license)', item)
            db.execute('PRAGMA user_version=1')
        if version < 2:
            db.execute('CREATE INDEX IF NOT EXISTS events_day ON events(day)')
            db.execute('PRAGMA user_version=2')
        if version < 3:
            db.execute('CREATE TABLE IF NOT EXISTS learners (id INTEGER PRIMARY KEY, code TEXT UNIQUE NOT NULL, name TEXT NOT NULL, pin_hash TEXT NOT NULL, failures INTEGER NOT NULL DEFAULT 0, locked_until REAL NOT NULL DEFAULT 0, auth_version INTEGER NOT NULL DEFAULT 1)')
            db.execute('CREATE TABLE IF NOT EXISTS assignments (id INTEGER PRIMARY KEY, learner_id INTEGER NOT NULL REFERENCES learners(id), target TEXT NOT NULL, title TEXT NOT NULL, due TEXT NOT NULL, instructions TEXT NOT NULL, status TEXT NOT NULL DEFAULT "todo", submission TEXT NOT NULL DEFAULT "", feedback TEXT NOT NULL DEFAULT "", created TEXT NOT NULL)')
            db.execute('CREATE INDEX IF NOT EXISTS assignments_learner ON assignments(learner_id,due)')
            db.execute('CREATE TABLE IF NOT EXISTS learning_progress (learner_id INTEGER NOT NULL REFERENCES learners(id), lesson TEXT NOT NULL, answers TEXT NOT NULL, completed TEXT, PRIMARY KEY(learner_id,lesson))')
            db.execute('PRAGMA user_version=3')
        # Version 4 was introduced by an earlier Edge build with additional
        # learner tables. Keep those tables intact and allow this build to
        # open the database even when no new columns are required here.
        if version < 4:
            db.execute('PRAGMA user_version=4')
    fts = False
    if not fallback:
        try:
            with db:
                db.execute('CREATE VIRTUAL TABLE IF NOT EXISTS resource_fts USING fts5(title,description,body,subject,content="resources",content_rowid="id")')
                db.execute("INSERT INTO resource_fts(resource_fts) VALUES ('rebuild')")
            fts = True
        except sqlite3.OperationalError as exc:
            if 'no such module' not in str(exc).lower():
                raise
    db.close()
    return fts


def reindex(db, enabled):
    if enabled:
        db.execute("INSERT INTO resource_fts(resource_fts) VALUES ('rebuild')")


def search(db, query, fts):
    words = re.findall(r'\w+', query, re.UNICODE)[:12]
    if not words:
        return []
    if fts:
        terms = ' OR '.join('"' + word + '"' for word in words)
        return db.execute('SELECT r.* FROM resource_fts f JOIN resources r ON r.id=f.rowid WHERE resource_fts MATCH ? ORDER BY bm25(resource_fts) LIMIT 60', (terms,)).fetchall()
    statement = 'SELECT * FROM resources WHERE lower(title || " " || description || " " || body || " " || subject) LIKE ? ESCAPE "\\" ORDER BY title LIMIT 60'
    found, seen = [], set()
    for word in words:
        term = '%' + word.lower().replace('_', '\\_') + '%'
        for row in db.execute(statement, (term,)).fetchall():
            if row['id'] not in seen:
                found.append(row)
                seen.add(row['id'])
                if len(found) == 60:
                    return found
    return found
