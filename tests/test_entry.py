import tempfile
import unittest
from pathlib import Path
from contextlib import closing
from werkzeug.security import generate_password_hash
from edge import create_app
from edge.db import connect

class EntryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.app = create_app({'TESTING': True, 'DATA_DIR': Path(self.temp.name)})
        self.client = self.app.test_client()
        with closing(connect(self.app.config['DATABASE'])) as db, db:
            db.execute('INSERT INTO admin VALUES(1,?)', (generate_password_hash('entry-test-pass'),))
            db.execute('INSERT INTO learners(code,name,pin_hash) VALUES(?,?,?)', ('DEMO01', 'Test learner', generate_password_hash('2468')))

    def post(self, url, **values):
        self.client.get('/welcome')
        with self.client.session_transaction() as state:
            values['csrf'] = state['csrf']
        return self.client.post(url, data=values)

    def test_gate_is_enforced_in_tests_and_production(self):
        for route in ['/', '/learn', '/library', '/search', '/admin', '/path/early-math/count']:
            self.assertEqual(self.client.get(route).location, '/welcome')
        for route in ['/welcome','/entry/student','/student','/admin/login']:
            response = self.client.get(route)
            self.assertEqual(response.status_code, 200)
            self.assertNotIn(b'Main navigation', response.data)
            self.assertNotIn(b'banner.png', response.data)

    def test_teacher_end_to_end(self):
        self.assertIn('/admin/login', self.client.get('/onboarding/teacher').location)
        self.assertIn(b'Unable to sign in', self.post('/admin/login', password='wrong').data)
        self.assertEqual(self.post('/admin/login', password='entry-test-pass').location, '/onboarding/teacher')
        self.assertEqual(self.client.get('/learn').location, '/welcome')
        for step in range(1,5):
            html = self.client.get('/onboarding/teacher?step='+str(step)).data
            self.assertIn(('Step '+str(step)+' of 4').encode(), html)
            self.assertNotIn(b'Main navigation', html)
        final = self.client.get('/onboarding/teacher?step=4').data
        self.assertIn(b'Enter teacher dashboard', final)
        self.assertNotIn(b'>Next ', final)
        self.assertEqual(self.post('/onboarding/teacher').location, '/admin')
        self.assertEqual(self.client.get('/admin').status_code, 200)

    def test_guest_entry_clears_previous_identity(self):
        self.post('/admin/login', password='entry-test-pass')
        self.assertEqual(self.post('/entry/guest').location, '/onboarding/student')
        with self.client.session_transaction() as state:
            self.assertNotIn('admin_token', state)
            self.assertNotIn('learner_id', state)
        self.assertIn(b'Start guest browsing', self.client.get('/onboarding/student?step=4').data)
        self.assertEqual(self.post('/onboarding/student').location, '/')
        self.assertEqual(self.client.get('/').status_code, 200)
        self.assertEqual(self.client.get('/admin').status_code, 302)

    def test_student_login_walkthrough_and_logout(self):
        self.assertEqual(self.post('/entry/student').location, '/student')
        self.assertIn(b'Check your learner code', self.post('/student', code='DEMO01', pin='9999').data)
        self.assertEqual(self.post('/student', code='DEMO01', pin='2468').location, '/onboarding/student')
        self.assertIn(b'Open my learning', self.client.get('/onboarding/student?step=4').data)
        self.assertEqual(self.post('/onboarding/student').location, '/student')
        self.assertIn(b'Hello, Test learner.', self.client.get('/student').data)
        self.assertEqual(self.post('/student/logout').location, '/welcome')
        self.assertEqual(self.client.get('/learn').location, '/welcome')

    def test_csrf_and_invalid_steps(self):
        self.assertEqual(self.client.post('/entry/guest').status_code, 400)
        self.post('/entry/guest')
        self.assertEqual(self.client.post('/onboarding/student').status_code, 400)
        for value, expected in [('bad',1),('-4',1),('999',4)]:
            self.assertIn(('Step '+str(expected)+' of 4').encode(), self.client.get('/onboarding/student?step='+value).data)
