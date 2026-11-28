from contextlib import closing
import hashlib
import io
import json
import re
import socket
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch
from werkzeug.security import generate_password_hash
from edge import create_app
from edge.db import connect, initialize, search, SCHEMA_VERSION
from edge.maintenance import backup, restore, host_lock

class EdgeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.data = Path(self.temp.name) / 'data'
        self.app = create_app({'TESTING':True,'DATA_DIR':self.data})
        self.client = self.app.test_client()
        with self.client.session_transaction() as state:
            state['edge_access'] = 'guest'

    def csrf(self, client=None):
        client = client or self.client
        client.get('/')
        with client.session_transaction() as state:
            return state['csrf']

    def post(self, path, data=None, client=None):
        client = client or self.client
        values = dict(data or {})
        values['csrf'] = self.csrf(client)
        return client.post(path, data=values)

    def login(self):
        with closing(connect(self.app.config['DATABASE'])) as db, db:
            db.execute('INSERT OR REPLACE INTO admin VALUES (1,?)',(generate_password_hash('test-only-password-123'),))
        response = self.post('/admin/login', {'password':'test-only-password-123'})
        self.assertEqual(response.status_code,302)
        self.post('/onboarding/teacher')
        self.assertEqual(self.client.get('/admin').status_code,200)

    def fields(self):
        return dict(title='Test resource',subject='Science',grade='All levels',language='English',description='A test description',source='Test author',license='CC0-1.0',body='A unique local lesson about zebras.\n\nTry: Count their stripes.')

    def test_main_pages_and_resources(self):
        for route in ['/','/learn','/library','/search','/ask','/status','/admin/login'] + [f'/resource/{i}' for i in range(1,8)]:
            self.assertEqual(self.client.get(route).status_code,200,route)
        self.assertEqual(self.client.get('/resource/99999').status_code,404)
        self.assertIn(b'1 resource',self.client.get('/library?subject=Science').data)
        self.assertIn(b'No resources',self.client.get('/library?language=Arabic').data)
        self.assertIn(b'Unavailable',self.client.get('/status').data)

    def test_embedded_activities_and_upload_isolation(self):
        from edge.activities import for_resource
        with closing(connect(self.app.config['DATABASE'])) as db:
            lessons = db.execute('SELECT * FROM resources').fetchall()
        for lesson in lessons:
            activity = for_resource(lesson)
            self.assertIsNotNone(activity, lesson['title'])
            page = self.client.get('/resource/' + str(lesson['id'])).data
            self.assertIn(b'data-activity=', page)
            self.assertIn(b'panel-read', page)
            self.assertEqual(len(activity['questions']), 3)
            for question in activity['questions']:
                self.assertTrue(0 <= question['answer'] < len(question['choices']))
                self.assertTrue(question['hint'] and question['explanation'])
        uploaded = dict(lessons[0])
        uploaded['source'] = 'Teacher upload'
        self.assertIsNone(for_resource(uploaded))

    def test_map_lesson_has_local_interactive_example(self):
        page = self.client.get('/resource/4').data
        self.assertIn(b'community-map', page)
        self.assertIn(b'Reading area', page)
        self.assertIn(b'Trace route', page)
        self.assertIn(b'data-map-answer', page)

    def test_fts_and_fallback(self):
        for fallback in [False,True]:
            fts = initialize(self.app.config['DATABASE'], fallback)
            with closing(connect(self.app.config['DATABASE'])) as db, db:
                self.assertTrue(search(db,'evaporation',fts))
                self.assertTrue(search(db,'fractions',fts))
                for q in ['"', '* OR NOT', '%_','\U0001f600', "x'; DROP TABLE resources; --"]:
                    search(db,q,fts)
                self.assertEqual(db.execute('SELECT count(*) FROM resources').fetchone()[0],7)

    def test_tutor_modes_unknown_and_privacy(self):
        for mode,expected in [('explain',b'A fraction'),('hint',b'Hint:'),('question',b'Try:')]:
            response = self.post('/ask',dict(question='How do fractions work?',mode=mode))
            self.assertEqual(response.status_code,200)
            self.assertIn(expected,response.data)
            self.assertIn(b'/resource/1',response.data)
        response = self.post('/ask',dict(question='zxqv unknownword',mode='explain'))
        self.assertIn(b'could not match',response.data)
        self.assertEqual(self.post('/ask',dict(question='x'*501)).status_code,400)
        self.assertEqual(self.post('/ask',dict(question='water',mode='invalid')).status_code,400)
        with closing(connect(self.app.config['DATABASE'])) as db, db:
            self.assertEqual([r[1] for r in db.execute('PRAGMA table_info(events)')],['id','kind','day'])
            self.assertNotIn('zxqv', '\n'.join(db.iterdump()))

    def test_access_and_csrf(self):
        for route in ['/admin','/admin/resource/new','/admin/resource/1/edit']:
            self.assertEqual(self.client.get(route).status_code,302)
        self.assertEqual(self.client.post('/admin/resource/new',data=self.fields()).status_code,400)
        self.assertEqual(self.post('/admin/resource/new',self.fields()).status_code,302)
        self.assertEqual(self.post('/admin/resource/1/delete',{'confirm':'yes'}).status_code,302)
        self.assertIn(b'Teacher access needs to be set up',self.client.get('/admin/login').data)
        self.login()
        self.assertEqual(self.client.post('/admin/resource/1/delete',data={'csrf':'bad','confirm':'yes'}).status_code,400)
        response = self.client.get('/admin')
        self.assertIn("frame-ancestors 'none'",response.headers['Content-Security-Policy'])
        self.assertEqual(response.headers['Cache-Control'],'no-store')

    def test_logout_revokes_replayed_cookie(self):
        self.login()
        token = self.csrf()
        cookie = self.client.get_cookie('session').value
        self.assertEqual(self.client.post('/admin/logout',data={'csrf':token}).status_code,302)
        self.client.set_cookie('session',cookie)
        self.assertEqual(self.client.get('/admin').status_code,302)

    def test_auth_expiry_and_rate_limit(self):
        self.login()
        with closing(connect(self.app.config['DATABASE'])) as db, db:
            db.execute('UPDATE auth_sessions SET expires=?',(time.time()-1,))
        self.assertEqual(self.client.get('/admin').status_code,302)
        for _ in range(5):
            self.post('/admin/login',{'password':'wrong'})
        self.assertEqual(self.post('/admin/login',{'password':'test-only-password-123'}).status_code,429)

    def test_create_edit_delete_and_search_updates(self):
        self.login()
        self.assertEqual(self.post('/admin/resource/new',self.fields()).status_code,302)
        with closing(connect(self.app.config['DATABASE'])) as db, db:
            rid = db.execute('SELECT max(id) FROM resources').fetchone()[0]
        self.assertIn(b'Test resource',self.post('/search',{'q':'zebras'}).data)
        edited = self.fields()
        edited.update(title='<script>alert(1)</script>',body='A different lesson about otters.')
        self.assertEqual(self.post(f'/admin/resource/{rid}/edit',edited).status_code,302)
        response = self.client.get(f'/resource/{rid}')
        self.assertIn(b'&lt;script&gt;',response.data)
        self.assertNotIn(b'<script>alert(1)</script>',response.data)
        self.assertNotIn(b'Test resource',self.post('/search',{'q':'zebras'}).data)
        self.assertEqual(self.post(f'/admin/resource/{rid}/delete').status_code,400)
        self.assertEqual(self.post(f'/admin/resource/{rid}/delete',{'confirm':'yes'}).status_code,302)
        self.assertEqual(self.client.get(f'/resource/{rid}').status_code,404)

    def test_upload_validation_and_paths(self):
        self.login()
        for name,content in [('bad.html',b'<script>bad</script>'),('fake.pdf',b'not pdf'),('fake.mp4',b'not video'),('bad.txt',b'\xff\x00'),('empty.txt',b'')]:
            fields = self.fields()
            fields['file'] = (io.BytesIO(content),name)
            self.assertEqual(self.post('/admin/resource/new',fields).status_code,400,name)
        fields = self.fields()
        fields['file'] = (io.BytesIO(b'Unique uploaded text about quokkas.'),'../../outside.txt')
        self.assertEqual(self.post('/admin/resource/new',fields).status_code,302)
        with closing(connect(self.app.config['DATABASE'])) as db, db:
            r = db.execute('SELECT * FROM resources ORDER BY id DESC').fetchone()
        self.assertRegex(r['filename'],r'^[a-f0-9]{32}\.txt$')
        response = self.client.get(f'/resource/{r["id"]}/file')
        self.assertIn('attachment',response.headers['Content-Disposition'])
        self.assertEqual(response.data,b'Unique uploaded text about quokkas.')
        response.close()
        self.assertIn(b'Test resource',self.post('/search',{'q':'quokkas'}).data)
        self.assertFalse((self.data.parent/'outside.txt').exists())
        with closing(connect(self.app.config['DATABASE'])) as db, db:
            db.execute('UPDATE resources SET filename=? WHERE id=?',('../../session.key',r['id']))
        self.assertEqual(self.client.get(f'/resource/{r["id"]}/file').status_code,404)

    def test_size_and_metadata_limits(self):
        self.login()
        fields = self.fields()
        fields['title'] = 'x'*161
        self.assertEqual(self.post('/admin/resource/new',fields).status_code,400)
        fields = self.fields()
        fields['subject'] = 'invented'
        self.assertEqual(self.post('/admin/resource/new',fields).status_code,400)
        # Request-level bound avoids reading arbitrarily large bodies.
        self.app.config['MAX_CONTENT_LENGTH'] = 1024
        self.assertEqual(self.client.post('/admin/resource/new', data=b'x'*2048,content_type='application/x-www-form-urlencoded').status_code,413)

    def test_restart_and_versioned_migrations(self):
        self.login()
        self.post('/admin/resource/new',self.fields())
        second = create_app({'TESTING':True,'DATA_DIR':self.data})
        browser = second.test_client()
        browser.get('/welcome')
        with browser.session_transaction() as state:
            state['edge_access'] = 'guest'
        self.assertIn(b'Test resource',browser.get('/library').data)
        with closing(connect(self.app.config['DATABASE'])) as db, db:
            db.execute('PRAGMA user_version=1')
        initialize(self.app.config['DATABASE'])
        with closing(connect(self.app.config['DATABASE'])) as db, db:
            self.assertEqual(db.execute('PRAGMA user_version').fetchone()[0],SCHEMA_VERSION)
            self.assertEqual(db.execute('SELECT count(*) FROM resources').fetchone()[0],8)
            db.execute('PRAGMA user_version=99')
        with self.assertRaises(RuntimeError):
            initialize(self.app.config['DATABASE'])

    def test_backup_restore_and_safety(self):
        self.login()
        fields = self.fields()
        fields['file'] = (io.BytesIO(b'Backup test text'),'lesson.txt')
        self.post('/admin/resource/new',fields)
        archive = Path(self.temp.name)/'backup.zip'
        backup(self.data,archive)
        destination = Path(self.temp.name)/'restored'
        restore(archive,destination)
        restored = create_app({'TESTING':True,'DATA_DIR':destination})
        browser = restored.test_client()
        browser.get('/welcome')
        with browser.session_transaction() as state:
            state['edge_access'] = 'guest'
        self.assertIn(b'Test resource',browser.get('/library').data)
        with closing(connect(destination/'edge.sqlite3')) as db, db:
            self.assertEqual(db.execute('SELECT count(*) FROM auth_sessions').fetchone()[0],0)
            r = db.execute('SELECT * FROM resources WHERE filename IS NOT NULL').fetchone()
        self.assertEqual((destination/'uploads'/r['filename']).read_bytes(),b'Backup test text')
        with self.assertRaises(ValueError):
            restore(archive,destination)
        import zipfile
        bad = Path(self.temp.name)/'unsafe.zip'
        content = b'bad'
        with zipfile.ZipFile(bad,'w') as z:
            z.writestr('../escape',content)
            z.writestr('edge.sqlite3',content)
            z.writestr('manifest.json',json.dumps({'version':1,'sha256':{n:hashlib.sha256(content).hexdigest() for n in ['../escape','edge.sqlite3']}}))
        with self.assertRaises(ValueError):
            restore(bad,Path(self.temp.name)/'unsafe')
        self.assertFalse((Path(self.temp.name)/'unsafe').exists())

    def test_offline_core_and_assets(self):
        # Block Python network use: all requests run in-process against local data.
        with patch.object(socket.socket,'connect',side_effect=AssertionError('Unexpected outbound network')), patch.object(socket,'create_connection',side_effect=AssertionError('Unexpected outbound network')):
            for route in ['/','/learn','/library','/resource/1','/search','/ask','/status']:
                response = self.client.get(route)
                self.assertEqual(response.status_code,200)
                for url in re.findall(r'(?:src|href)="([^"]+)"',response.get_data(as_text=True)):
                    self.assertTrue(url.startswith(('/','#')),url)
            self.assertEqual(self.post('/search',{'q':'fractions'}).status_code,200)
            self.assertEqual(self.post('/ask',{'question':'water','mode':'hint'}).status_code,200)
        for name in ['style.css','app.js']:
            response = self.client.get('/static/'+name)
            self.assertEqual(response.status_code,200)
            self.assertNotRegex(response.get_data(as_text=True),r'https?://|@import|fetch\(')
            response.close()


    def test_command_line_restart_backup_and_host_lock(self):
        import os
        import subprocess
        import sys
        env = dict(os.environ, EDGE_DATA_DIR=str(self.data))
        root = Path(__file__).resolve().parent.parent
        self.login()
        self.post('/admin/resource/new',self.fields())
        def run(*args):
            return subprocess.run([sys.executable,str(root/'manage.py'),*args],env=env,capture_output=True,text=True,timeout=30)
        with host_lock(self.data):
            blocked = run('init-db')
            self.assertNotEqual(blocked.returncode,0)
            self.assertIn('Stop the running',blocked.stderr)
        restarted = run('init-db')
        self.assertEqual(restarted.returncode,0,restarted.stderr)
        with closing(connect(self.app.config['DATABASE'])) as db:
            self.assertEqual(db.execute('SELECT count(*) FROM resources').fetchone()[0],8)
        archive = Path(self.temp.name)/'cli.zip'
        response = run('backup',str(archive))
        self.assertEqual(response.returncode,0,response.stderr)
        target = Path(self.temp.name)/'cli-restored'
        response = run('restore',str(archive),'--destination',str(target))
        self.assertEqual(response.returncode,0,response.stderr)
        with closing(connect(target/'edge.sqlite3')) as db:
            self.assertEqual(db.execute('SELECT count(*) FROM resources').fetchone()[0],8)

    def test_clean_core_assets_and_supported_file_delivery(self):
        for name in ['fonts/Manrope-Variable.ttf']:
            response = self.client.get('/static/'+name)
            self.assertEqual(response.status_code,200)
            self.assertGreater(len(response.data),1000)
            response.close()
        self.assertIn(b'brand-logo',self.client.get('/').data)
        self.assertEqual(self.client.get('/static/brand/logo-transparent.png').status_code,404)
        self.login()
        for name,content,media in [('sample.pdf',b'%PDF-1.4\nTest fixture','application/pdf'),('sample.mp3',b'ID3\x04\x00\x00'+b'\x00'*20,'audio/mpeg'),('sample.mp4',b'\x00\x00\x00\x18ftypisom'+b'\x00'*20,'video/mp4')]:
            fields = self.fields()
            fields['file'] = (io.BytesIO(content),name)
            self.assertEqual(self.post('/admin/resource/new',fields).status_code,302)
            with closing(connect(self.app.config['DATABASE'])) as db:
                rid = db.execute('SELECT max(id) FROM resources').fetchone()[0]
            response = self.client.get(f'/resource/{rid}/file')
            self.assertEqual(response.mimetype,media)
            self.assertEqual(response.data,content)
            response.close()

if __name__ == '__main__':
    unittest.main()
