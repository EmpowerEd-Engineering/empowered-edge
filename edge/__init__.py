"""EmpowerEd Edge application factory."""
import hashlib
import json
import os
import re
import secrets
import time
from datetime import timedelta
from functools import wraps
from pathlib import Path

from flask import Flask, abort, flash, g, redirect, render_template, request, send_file, session, url_for
from werkzeug.security import check_password_hash
from .db import connect, initialize, reindex, search
from .services import DemoTutor, DeviceService

ROOT = Path(__file__).resolve().parent.parent
SUBJECTS = ['Mathematics', 'Science', 'Language Arts', 'Social Studies', 'Technology', 'Life Skills', 'Reference']
GRADES = ['All levels', 'Primary (1–5)', 'Middle (6–8)', 'Secondary (9–12)']
FORMATS = ['Lesson', 'Text', 'PDF', 'Audio', 'Video']
UPLOADS = {'.txt': ('Text', 'text/plain'), '.pdf': ('PDF', 'application/pdf'), '.mp3': ('Audio', 'audio/mpeg'), '.mp4': ('Video', 'video/mp4')}


def create_app(overrides=None):
    cfg = {}
    config_path = Path(os.environ.get('EDGE_CONFIG', ROOT / 'config.json'))
    if config_path.exists():
        cfg = json.loads(config_path.read_text(encoding='utf-8'))
    data = Path(os.environ.get('EDGE_DATA_DIR', cfg.get('data_dir', 'data'))).expanduser()
    if not data.is_absolute():
        data = ROOT / data
    app = Flask(__name__, template_folder=str(ROOT / 'templates'), static_folder=str(ROOT / 'static'))
    app.config.update(DATA_DIR=data, DEVICE_ID=os.environ.get('EDGE_DEVICE_ID', cfg.get('device_id', 'EDGE-001')), HOST=os.environ.get('EDGE_HOST', cfg.get('host', '127.0.0.1')), PORT=int(os.environ.get('EDGE_PORT', cfg.get('port', 8080))), FORCE_FALLBACK=cfg.get('force_search_fallback', False), MAX_CONTENT_LENGTH=32 * 1024 * 1024, MAX_FORM_MEMORY_SIZE=256 * 1024, MAX_FORM_PARTS=30, SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE='Strict', SESSION_COOKIE_SECURE=cfg.get('secure_cookie', False), PERMANENT_SESSION_LIFETIME=timedelta(hours=8), DEBUG=False)
    if overrides:
        app.config.update(overrides)
    from .workshops import bp as workshop_routes
    app.register_blueprint(workshop_routes)
    from .courses import bp as course_routes
    app.register_blueprint(course_routes)
    data = Path(app.config['DATA_DIR']).resolve()
    app.config['DATA_DIR'] = data
    data.mkdir(parents=True, exist_ok=True)
    (data / 'uploads').mkdir(exist_ok=True)
    key = data / 'session.key'
    if not key.exists():
        try:
            with key.open('x', encoding='ascii') as out:
                out.write(secrets.token_hex(32))
            key.chmod(0o600)
        except FileExistsError:
            pass
    app.secret_key = key.read_text(encoding='ascii').strip()
    app.config['DATABASE'] = data / 'edge.sqlite3'
    app.config['FTS'] = initialize(app.config['DATABASE'], app.config['FORCE_FALLBACK'])
    app.extensions['tutor'] = DemoTutor()
    app.extensions['device'] = DeviceService()
    locale = json.loads((ROOT / 'locales' / 'en.json').read_text(encoding='utf-8'))

    def db():
        if 'db' not in g:
            g.db = connect(app.config['DATABASE'])
        return g.db

    def event(kind):
        with db():
            db().execute("INSERT INTO events(kind,day) VALUES (?,date('now'))", (kind,))
            db().execute("DELETE FROM events WHERE day < date('now','-90 days')")

    def authorized():
        token = session.get('admin_token', '')
        if not token:
            return False
        return db().execute('SELECT 1 FROM auth_sessions WHERE token_hash=? AND expires>?', (hashlib.sha256(token.encode()).hexdigest(), time.time())).fetchone() is not None

    def admin_required(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            if not authorized():
                return redirect(url_for('login'))
            return fn(*args, **kwargs)
        return wrapper

    from .learning import register_learning
    register_learning(app, db, authorized)

    @app.before_request
    def protection():
        if request.endpoint == 'static':
            return
        if 'csrf' not in session:
            session['csrf'] = secrets.token_urlsafe(32)
        if request.method == 'POST':
            supplied = request.form.get('csrf', '')
            if not secrets.compare_digest(supplied, session['csrf']):
                abort(400, 'Your form expired. Reload the page and try again.')
        open_paths = request.path in ('/welcome', '/entry/student', '/entry/guest', '/student', '/onboarding/student', '/onboarding/teacher', '/admin/login')
        if not session.get('edge_access') and not open_paths:
            return redirect('/welcome')
        if not session.get('counted'):
            event('session')
            session['counted'] = True

    @app.after_request
    def headers(response):
        response.headers['Content-Security-Policy'] = "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self'; media-src 'self'; connect-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'"
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'DENY'
        if request.endpoint == 'offline_simulation':
            response.headers['Content-Security-Policy'] = "default-src 'none'; script-src 'unsafe-inline' 'unsafe-eval'; style-src 'unsafe-inline'; img-src data: blob:; font-src data:; media-src data: blob:; connect-src 'none'; frame-ancestors 'self'; base-uri 'none'; form-action 'none'; sandbox allow-scripts"
            response.headers['X-Frame-Options'] = 'SAMEORIGIN'
        response.headers['Referrer-Policy'] = 'no-referrer'
        if request.endpoint != 'static':
            response.headers['Cache-Control'] = 'no-store'
        return response

    @app.teardown_appcontext
    def close(exc):
        if 'db' in g:
            g.db.close()

    @app.context_processor
    def context():
        from .activities import for_resource
        return dict(device_id=app.config['DEVICE_ID'], t=locale, subjects=SUBJECTS, grades=GRADES, formats=FORMATS, csrf=session.get('csrf', ''), is_admin=authorized(), edge_access=bool(session.get('edge_access')), activity_for=for_resource)

    @app.get('/')
    def home():
        resources = db().execute('SELECT * FROM resources ORDER BY id LIMIT 3').fetchall()
        counts = {r['subject']: r['n'] for r in db().execute('SELECT subject,count(*) n FROM resources GROUP BY subject')}
        return render_template('home.html', resources=resources, counts=counts, total=sum(counts.values()))

    @app.get('/welcome')
    def welcome():
        return render_template('welcome.html')

    @app.route('/entry/student', methods=['GET', 'POST'])
    def student_entry():
        if request.method == 'POST':
            session.clear()
            return redirect('/student')
        return render_template('student_entry.html')

    @app.post('/entry/guest')
    def guest_entry():
        session.clear()
        session['entry_role'] = 'guest'
        return redirect('/onboarding/student')

    def tour_step():
        try:
            return max(1, min(4, int(request.args.get('step', '1'))))
        except ValueError:
            return 1

    @app.route('/onboarding/teacher', methods=['GET', 'POST'])
    def teacher_onboarding():
        if not authorized():
            return redirect('/admin/login?next=/onboarding/teacher')
        if request.method == 'POST':
            session['teacher_onboarded'] = True
            session['edge_access'] = 'teacher'
            return redirect('/admin')
        return render_template('onboarding_access.html', role='teacher', logged_in=True, step=tour_step())

    @app.route('/onboarding/student', methods=['GET', 'POST'])
    def student_onboarding():
        who = db().execute('SELECT id FROM learners WHERE id=? AND auth_version=?', (session.get('learner_id'), session.get('learner_version'))).fetchone()
        if not who and session.get('entry_role') != 'guest' and session.get('edge_access') != 'guest':
            return redirect('/entry/student')
        if request.method == 'POST':
            session['student_onboarded'] = True
            session['edge_access'] = 'student' if who else 'guest'
            return redirect('/student' if who else '/')
        return render_template('onboarding_access.html', role='student', logged_in=bool(who), step=tour_step())

    @app.get('/learn')
    def learn():
        resources = db().execute('SELECT * FROM resources WHERE format="Lesson" ORDER BY subject,title').fetchall()
        from .workshops import WORKSHOPS
        from .courses import get_course
        return render_template('learning_hub.html', resources=resources, workshops=WORKSHOPS, flagship_course=get_course('electricity-circuits'), python_installed=(ROOT / 'content' / 'python-introduction.txt').exists())

    @app.get('/library')
    def library():
        filters = {k: request.args.get(k, '')[:80] for k in ('subject', 'grade', 'language', 'format')}
        clauses, values = [], []
        for key in ('subject', 'grade', 'language', 'format'):
            if filters[key]:
                clauses.append({'subject': 'subject=?', 'grade': 'grade=?', 'language': 'language=?', 'format': 'format=?'}[key])
                values.append(filters[key])
        base_query = 'SELECT * FROM resources'
        query = base_query if not clauses else base_query + ' WHERE ' + ' AND '.join(clauses)
        resources = db().execute(query + ' ORDER BY title', values).fetchall()
        languages = [r[0] for r in db().execute('SELECT DISTINCT language FROM resources ORDER BY language')]
        return render_template('library.html', resources=resources, filters=filters, learning=False, languages=languages)

    @app.route('/search', methods=['GET', 'POST'])
    def search_page():
        q = request.form.get('q', '')[:200].strip() if request.method == 'POST' else ''
        results = search(db(), q, app.config['FTS']) if q else []
        if q:
            event('search')
        from .workshops import WORKSHOPS
        words = re.findall(r'\w+', q.casefold())[:12]
        workshops = [w for w in WORKSHOPS if any(word in json.dumps(w, ensure_ascii=False).casefold() for word in words)]
        path_file = ROOT / 'content' / 'learning-paths.json'
        all_paths = json.loads(path_file.read_text(encoding='utf-8')) if path_file.exists() else []
        learning_paths = [p for p in all_paths if any(word in json.dumps(p, ensure_ascii=False).casefold() for word in words)]
        reference_path = ROOT / 'content' / 'python-introduction.txt'
        python_match = bool(words and reference_path.exists() and any(word in reference_path.read_text(encoding='utf-8').casefold() for word in words))
        return render_template('search.html', q=q, resources=results, fts=app.config['FTS'], workshops=workshops, learning_paths=learning_paths, python_match=python_match)

    @app.get('/admin/learning-guide')
    @admin_required
    def learning_guide():
        return render_template('learning_guide.html')

    @app.get('/resource/<int:resource_id>')
    def resource(resource_id):
        r = db().execute('SELECT * FROM resources WHERE id=?', (resource_id,)).fetchone()
        if not r:
            abort(404)
        event('resource_view')
        from .activities import for_resource
        return render_template('resource.html', r=r, activity=for_resource(r))

    @app.get('/resource/<int:resource_id>/file')
    def resource_file(resource_id):
        r = db().execute('SELECT * FROM resources WHERE id=?', (resource_id,)).fetchone()
        if not r or not r['filename']:
            abort(404)
        directory = (data / 'uploads').resolve()
        path = (directory / r['filename']).resolve()
        if path.parent != directory or not path.is_file():
            abort(404)
        ext = path.suffix.lower()
        return send_file(path, mimetype=UPLOADS[ext][1], as_attachment=r['format'] not in ('Audio', 'Video'), download_name='resource-' + str(resource_id) + ext, conditional=True)

    @app.route('/ask', methods=['GET', 'POST'])
    def ask():
        answer = None
        question = ''
        mode = 'explain'
        if request.method == 'POST':
            question = request.form.get('question', '').strip()
            mode = request.form.get('mode', 'explain')
            if not 1 <= len(question) <= 500 or mode not in ('explain', 'hint', 'question'):
                abort(400, 'Enter a question of 1–500 characters and choose a tutor option.')
            answer = app.extensions['tutor'].answer(question, db(), app.config['FTS'], mode)
            event('tutor')
        return render_template('ask.html', answer=answer, question=question, mode=mode)

    @app.get('/status')
    def status():
        return render_template('status.html', status=app.extensions['device'].read(data, app.config['DEVICE_ID']), total=db().execute('SELECT count(*) FROM resources').fetchone()[0], fts=app.config['FTS'])

    @app.route('/practice', methods=['GET', 'POST'])
    def practice():
        questions = [
            {'prompt': 'Which fraction is equal to one half?', 'choices': ['1/3', '2/4', '3/4'], 'answer': '2/4', 'why': 'Two of four equal parts cover the same amount as one of two equal parts.'},
            {'prompt': 'What happens during evaporation?', 'choices': ['Liquid becomes gas', 'Gas becomes liquid', 'Solid becomes liquid'], 'answer': 'Liquid becomes gas', 'why': 'Heat can change liquid water into water vapor.'},
            {'prompt': 'What does an algorithm need to be?', 'choices': ['A guess', 'A clear sequence of steps', 'A picture only'], 'answer': 'A clear sequence of steps', 'why': 'A person or computer should be able to follow the instructions without guessing.'}
        ]
        result = None
        index = int(session.get('practice_index', 0)) % len(questions)
        if request.method == 'POST':
            selected = request.form.get('choice', '')
            current = questions[index]
            result = {'correct': selected == current['answer'], 'selected': selected, 'answer': current['answer'], 'why': current['why']}
            session['practice_index'] = (index + 1) % len(questions)
            event('activity_attempt')
        return render_template('practice.html', question=questions[index], result=result, total=len(questions))

    @app.route('/admin/login', methods=['GET', 'POST'])
    def login():
        admin = db().execute('SELECT * FROM admin WHERE id=1').fetchone()
        if request.method == 'POST':
            limit = db().execute('SELECT * FROM login_limit WHERE id=1').fetchone()
            if limit['locked_until'] > time.time():
                abort(429, 'Sign-in is temporarily paused. Try again in five minutes.')
            password = request.form.get('password', '')
            if admin and len(password) <= 256 and check_password_hash(admin['password_hash'], password):
                session.clear()
                session.permanent = True
                token = secrets.token_urlsafe(32)
                session['admin_token'] = token
                session['entry_role'] = 'teacher'
                session['counted'] = True
                with db():
                    db().execute('DELETE FROM auth_sessions WHERE expires<?', (time.time(),))
                    db().execute('INSERT INTO auth_sessions VALUES (?,?)', (hashlib.sha256(token.encode()).hexdigest(), time.time() + 8*3600))
                    db().execute('UPDATE login_limit SET failures=0,locked_until=0 WHERE id=1')
                return redirect('/onboarding/teacher')
            with db():
                failures = limit['failures'] + 1 if limit['locked_until'] == 0 else 1
                db().execute('UPDATE login_limit SET failures=?,locked_until=? WHERE id=1', (failures, time.time()+300 if failures >= 5 else 0))
            flash('Unable to sign in. Check your password.', 'error')
        return render_template('login.html', configured=bool(admin))

    @app.post('/admin/logout')
    @admin_required
    def logout():
        with db():
            db().execute('DELETE FROM auth_sessions WHERE token_hash=?', (hashlib.sha256(session['admin_token'].encode()).hexdigest(),))
        session.clear()
        return redirect(url_for('home'))

    @app.get('/admin')
    @admin_required
    def admin_page():
        counts = {r['kind']: r['n'] for r in db().execute("SELECT kind,count(*) n FROM events WHERE day >= date('now','-90 days') GROUP BY kind")}
        return render_template('admin.html', counts=counts, resources=db().execute('SELECT * FROM resources ORDER BY id DESC').fetchall())


    def validated_fields():
        limits = {'title':160, 'subject':80, 'grade':80, 'language':60, 'description':600, 'source':300, 'license':160}
        fields = {}
        for key, limit in limits.items():
            value = request.form.get(key, '').strip()
            if not 1 <= len(value) <= limit or any(ord(c) < 32 for c in value):
                abort(400, 'Complete all resource details within the displayed limits.')
            fields[key] = value
        if fields['subject'] not in SUBJECTS or fields['grade'] not in GRADES:
            abort(400, 'Choose a listed subject and grade level.')
        return fields

    @app.route('/admin/resource/new', methods=['GET', 'POST'])
    @admin_required
    def new_resource():
        if request.method == 'GET':
            return render_template('edit.html', r=None)
        fields = validated_fields()
        body = request.form.get('body', '').strip()
        if len(body) > 100000:
            abort(400, 'Lesson text is too long.')
        fields.update(body=body, filename=None, format='Lesson')
        upload = request.files.get('file')
        target = None
        if upload and upload.filename:
            ext = Path(upload.filename).suffix.lower()
            if ext not in UPLOADS:
                abort(400, 'Supported files: UTF-8 TXT, PDF, MP3, and MP4.')
            content = upload.read(30 * 1024 * 1024 + 1)
            if len(content) > 30 * 1024 * 1024:
                abort(413, 'The file exceeds 30 MiB.')
            if not content:
                abort(400, 'The uploaded file is empty.')
            if ext == '.txt':
                try:
                    body = content.decode('utf-8-sig')
                except UnicodeDecodeError:
                    abort(400, 'Text files must use UTF-8 encoding.')
                if len(body) > 100000 or any(ord(c) < 32 and c not in '\n\r\t' for c in body):
                    abort(400, 'Text files must contain at most 100,000 characters of plain text.')
                fields['body'] = body
            else:
                fields['body'] = ''
                valid = (ext == '.pdf' and content.startswith(b'%PDF-')) or (ext == '.mp3' and (content.startswith(b'ID3') or (len(content)>1 and content[0]==255 and content[1]&224==224))) or (ext == '.mp4' and len(content)>12 and content[4:8]==b'ftyp')
                if not valid:
                    abort(400, 'The file header does not match its extension.')
            fields['format'] = UPLOADS[ext][0]
            fields['filename'] = secrets.token_hex(16) + ext
            target = data / 'uploads' / fields['filename']
            target.write_bytes(content)
        elif not body:
            abort(400, 'Add lesson text or choose a local file.')
        try:
            with db():
                db().execute('INSERT INTO resources(title,subject,grade,language,description,source,license,body,filename,format) VALUES (:title,:subject,:grade,:language,:description,:source,:license,:body,:filename,:format)', fields)
                reindex(db(), app.config['FTS'])
        except Exception:
            if target:
                target.unlink(missing_ok=True)
            raise
        flash('Resource added. It is ready for learners.')
        return redirect(url_for('admin_page'))

    @app.route('/admin/resource/<int:resource_id>/edit', methods=['GET','POST'])
    @admin_required
    def edit_resource(resource_id):
        r = db().execute('SELECT * FROM resources WHERE id=?', (resource_id,)).fetchone()
        if not r:
            abort(404)
        if request.method == 'POST':
            fields = validated_fields()
            fields['body'] = request.form.get('body', '').strip() if r['format'] == 'Lesson' else r['body']
            if r['format'] == 'Lesson' and not 1 <= len(fields['body']) <= 100000:
                abort(400, 'Lesson text must have 1–100,000 characters.')
            fields['id'] = resource_id
            with db():
                db().execute('UPDATE resources SET title=:title,subject=:subject,grade=:grade,language=:language,description=:description,source=:source,license=:license,body=:body WHERE id=:id', fields)
                reindex(db(), app.config['FTS'])
            flash('Resource updated.')
            return redirect(url_for('admin_page'))
        return render_template('edit.html', r=r)

    @app.post('/admin/resource/<int:resource_id>/delete')
    @admin_required
    def delete_resource(resource_id):
        if request.form.get('confirm') != 'yes':
            abort(400, 'Confirm deletion first.')
        r = db().execute('SELECT * FROM resources WHERE id=?', (resource_id,)).fetchone()
        if not r:
            abort(404)
        with db():
            db().execute('DELETE FROM resources WHERE id=?', (resource_id,))
            reindex(db(), app.config['FTS'])
        if r['filename']:
            directory = (data / 'uploads').resolve()
            path = (directory / r['filename']).resolve()
            if path.parent == directory:
                path.unlink(missing_ok=True)
        flash('Resource deleted.')
        return redirect(url_for('admin_page'))

    for code in (400, 404, 413, 429):
        def handler(error):
            messages = {404:'That resource or page could not be found.', 413:'The upload is too large. Maximum file size is 30 MiB.'}
            return render_template('error.html', code=error.code, message=messages.get(error.code, error.description)), error.code
        app.register_error_handler(code, handler)

    return app
