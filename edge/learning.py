"""Local learner identity, teacher assignments and guided learning paths."""
import json
import secrets
import time
from datetime import date, timedelta
from functools import wraps
from pathlib import Path
from flask import abort, flash, redirect, render_template, request, session, send_file
from werkzeug.security import check_password_hash, generate_password_hash

ROOT = Path(__file__).resolve().parent.parent

def paths():
    file = ROOT / 'content/learning-paths.json'
    return json.loads(file.read_text(encoding='utf-8')) if file.exists() else []

def register_learning(app, db, authorized):
    def teacher(fn):
        @wraps(fn)
        def wrapped(*a, **kw):
            if not authorized():
                return redirect('/admin/login')
            return fn(*a, **kw)
        return wrapped

    def learner():
        return db().execute('SELECT id,name,code FROM learners WHERE id=? AND auth_version=?', (session.get('learner_id'),session.get('learner_version'))).fetchone()

    def catalog():
        items = {}
        for key, source in sources().items():
            items['/collection/' + key] = source['title'] + ' · ' + source['type']
        for p in paths():
            items['/path/' + p['id']] = p['title'] + ' · complete path'
            for l in p['lessons']:
                items['/path/' + p['id'] + '/' + l['id']] = p['title'] + ' · ' + l['title']
        for r in db().execute('SELECT id,title FROM resources'):
            items['/resource/' + str(r['id'])] = r['title']
        for item in illustration_catalog():
            items['/illustration/' + item['id']] = item['title'] + ' · ' + item['category']
        from .workshops import WORKSHOPS
        for w in WORKSHOPS:
            items['/workshop/' + w['slug']] = w['title'] + ' · studio'
        return items

    def sources():
        file = ROOT / 'content/source-pack.json'
        return json.loads(file.read_text(encoding='utf-8')) if file.exists() else {}

    def illustration_catalog():
        file = ROOT / 'static/downloads/EmpowerEd Illustration Library/manifest.json'
        return json.loads(file.read_text(encoding='utf-8')) if file.exists() else []

    @app.get('/simulation/<source_id>')
    def offline_simulation(source_id):
        source = sources().get(source_id)
        if not source or source['type'] != 'simulation': abort(404)
        file = ROOT / 'content/simulations' / source['file']
        if file.parent.resolve() != (ROOT/'content/simulations').resolve(): abort(404)
        return send_file(file, mimetype='text/html', conditional=True)

    @app.get('/collections')
    def collections():
        return render_template('collections.html', sources=sources())

    @app.get('/illustrations')
    def illustrations():
        return render_template('illustrations.html', illustrations=illustration_catalog())

    @app.get('/illustration/<illustration_id>')
    def illustration_lesson(illustration_id):
        item = next((x for x in illustration_catalog() if x['id'] == illustration_id), None)
        if not item: abort(404)
        return render_template('illustration_lesson.html', item=item)

    @app.get('/collection/<source_id>')
    def collection_item(source_id):
        source = sources().get(source_id)
        if not source: abort(404)
        linked = [dict(title=l['title'],url='/path/'+p['id']+'/'+l['id']) for p in paths() for l in p['lessons'] if l.get('resource') == source_id]
        return render_template('collection_item.html', source=source, source_id=source_id, linked=linked)

    @app.context_processor
    def learning_context():
        who = learner()
        count = db().execute('SELECT count(*) FROM assignments WHERE learner_id=? AND status="todo"', (who['id'],)).fetchone()[0] if who else 0
        available_paths = paths()
        week_start = (date.today() - timedelta(days=date.today().weekday())).isoformat()
        weekly = db().execute('SELECT count(*) FROM learning_progress WHERE learner_id=? AND completed>=?', (who['id'], week_start)).fetchone()[0] if who else 0
        return dict(
            current_learner=who,
            todo_count=count,
            learning_paths=available_paths,
            progress={'weekly': weekly, 'goal': 5},
            active_paths=[],
            recommended_paths=available_paths,
            saved_paths=[],
        )

    @app.route('/student', methods=['GET', 'POST'])
    def student():
        if request.method == 'POST':
            code = request.form.get('code', '').strip().upper()[:20]
            row = db().execute('SELECT * FROM learners WHERE code=?', (code,)).fetchone()
            valid = row and row['locked_until'] <= time.time() and check_password_hash(row['pin_hash'], request.form.get('pin', '')[:64])
            if valid:
                with db(): db().execute('UPDATE learners SET failures=0,locked_until=0 WHERE id=?', (row['id'],))
                session.clear()
                session['learner_id'] = row['id']
                session['learner_version'] = row['auth_version']
                session['entry_role'] = 'student'
                return redirect('/onboarding/student')
            if row and row['locked_until'] <= time.time():
                failures = row['failures'] + 1
                with db(): db().execute('UPDATE learners SET failures=?,locked_until=? WHERE id=?', (failures, time.time()+300 if failures >= 5 else 0, row['id']))
            flash('Check your learner code and PIN. After five attempts, wait five minutes.', 'error')
        who = learner()
        if not who:
            return render_template('student_login.html')
        tasks = db().execute('SELECT * FROM assignments WHERE learner_id=? ORDER BY due,id', (who['id'],)).fetchall() if who else []
        return render_template('student.html', learner=who, assignments=tasks, today=date.today().isoformat())

    @app.post('/student/logout')
    def student_logout():
        session.clear()
        return redirect('/welcome')

    @app.post('/student/assignment/<int:task_id>')
    def submit_assignment(task_id):
        who = learner()
        if not who: return redirect('/student')
        task = db().execute('SELECT * FROM assignments WHERE id=? AND learner_id=?', (task_id,who['id'])).fetchone()
        if not task: abort(404)
        note = request.form.get('submission','').strip()
        if not 20 <= len(note) <= 3000:
            flash('Explain what you did or learned in 20–3,000 characters.', 'error')
        elif task['status'] != 'reviewed':
            with db(): db().execute('UPDATE assignments SET status="submitted",submission=? WHERE id=? AND learner_id=?', (note, task_id, who['id']))
            flash('Submitted for your teacher to review. This is not an automatic mastery score.', 'success')
        return redirect('/student')

    @app.route('/admin/assignments', methods=['GET','POST'])
    @teacher
    def teacher_assignments():
        if request.method == 'POST':
            action = request.form.get('action')
            if action == 'learner':
                name, pin = request.form.get('name','').strip(), request.form.get('pin','')
                if not 1 <= len(name) <= 50 or not pin.isascii() or not pin.isdigit() or not 4 <= len(pin) <= 8:
                    flash('Use a nickname of 1–50 characters and a 4–8 digit PIN.', 'error')
                else:
                    code = secrets.token_hex(3).upper()
                    with db(): db().execute('INSERT INTO learners(code,name,pin_hash) VALUES (?,?,?)', (code,name,generate_password_hash(pin,method='scrypt')))
                    flash(f'Learner created. Code: {code}. Give the learner this code and the PIN you chose.', 'success')
            elif action == 'reset-pin':
                pin = request.form.get('pin','')
                if pin.isascii() and pin.isdigit() and 4 <= len(pin) <= 8:
                    with db(): db().execute('UPDATE learners SET pin_hash=?,failures=0,locked_until=0,auth_version=auth_version+1 WHERE id=?', (generate_password_hash(pin,method='scrypt'), request.form.get('learner')))
                    flash('PIN updated.', 'success')
                else: flash('Use a 4–8 digit PIN.', 'error')
            elif action == 'assign':
                target, due = request.form.get('target',''), request.form.get('due','')
                targets = catalog()
                try:
                    due = date.fromisoformat(due).isoformat()
                    if target not in targets: raise ValueError()
                    students = db().execute('SELECT id FROM learners' if request.form.get('learner') == 'all' else 'SELECT id FROM learners WHERE id=?', () if request.form.get('learner') == 'all' else (request.form.get('learner'),)).fetchall()
                    if not students: raise ValueError()
                    with db():
                        for s in students:
                            db().execute('INSERT INTO assignments(learner_id,target,title,due,instructions,created) VALUES (?,?,?,?,?,?)', (s['id'],target,targets[target],due,request.form.get('instructions','')[:2000],date.today().isoformat()))
                    flash(f'Assigned to {len(students)} learner(s).', 'success')
                except ValueError: flash('Choose a learner, an available lesson or resource, and a valid due date.', 'error')
            elif action == 'review':
                status = 'reviewed' if request.form.get('outcome') == 'reviewed' else 'todo'
                with db(): db().execute('UPDATE assignments SET status=?,feedback=? WHERE id=?', (status,request.form.get('feedback','')[:2000],request.form.get('assignment')))
                flash('Review saved.', 'success')
            return redirect('/admin/assignments')
        students = db().execute('SELECT id,name,code FROM learners ORDER BY name').fetchall()
        tasks = db().execute('SELECT a.*,l.name FROM assignments a JOIN learners l ON l.id=a.learner_id ORDER BY a.due,a.id DESC').fetchall()
        return render_template('teacher_assignments.html', learners=students, assignments=tasks, catalog=catalog())

    @app.get('/paths')
    def all_paths():
        return render_template('paths.html', paths=paths())

    @app.get('/path/<path_id>')
    def learning_path(path_id):
        p = next((p for p in paths() if p['id']==path_id), None)
        if not p: abort(404)
        who = learner()
        done = {r['lesson'] for r in db().execute('SELECT lesson FROM learning_progress WHERE learner_id=? AND completed IS NOT NULL', (who['id'],))} if who else set()
        return render_template('learning_path.html', path=p, done=done)

    @app.route('/path/<path_id>/<lesson_id>', methods=['GET','POST'])
    def guided_lesson(path_id, lesson_id):
        p = next((p for p in paths() if p['id']==path_id), None)
        lesson = next((l for l in p['lessons'] if l['id']==lesson_id), None) if p else None
        if not lesson: abort(404)
        who, feedback, saved = learner(), [], {}
        key = path_id + '/' + lesson_id
        if who:
            row = db().execute('SELECT answers FROM learning_progress WHERE learner_id=? AND lesson=?', (who['id'],key)).fetchone()
            saved = json.loads(row['answers']) if row else {}
        if request.method == 'POST':
            if not who: return redirect('/student')
            passed = True
            for i,q in enumerate(lesson['checks']):
                answer = request.form.get('q'+str(i),'').strip()[:1500]
                saved['q'+str(i)] = answer
                ok = answer == str(q['answer']) if 'choices' in q else len(answer) >= 35
                passed = passed and ok
                feedback.append({'ok':ok,'text':q['feedback'] if 'choices' in q else ('Your reflection is saved for discussion; it has not been automatically graded.' if ok else 'Add a specific example and your reasoning (at least 35 characters).')})
            completed = date.today().isoformat() if passed else None
            with db(): db().execute('INSERT INTO learning_progress(learner_id,lesson,answers,completed) VALUES (?,?,?,?) ON CONFLICT(learner_id,lesson) DO UPDATE SET answers=excluded.answers,completed=excluded.completed', (who['id'],key,json.dumps(saved),completed))
            if passed: flash('Lesson checks complete. Your reflection is saved; discuss it with your teacher.', 'success')
        sources_file = ROOT / 'content/source-pack.json'
        sources = json.loads(sources_file.read_text(encoding='utf-8')) if sources_file.exists() else {}
        resource = sources.get(lesson.get('resource'))
        index = p['lessons'].index(lesson)
        return render_template('guided_lesson.html', path=p, lesson=lesson, source=resource, feedback=feedback, saved=saved, next_lesson=p['lessons'][index+1] if index+1 < len(p['lessons']) else None)
