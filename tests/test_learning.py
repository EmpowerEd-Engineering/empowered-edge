import json
import socket
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch
from werkzeug.security import generate_password_hash
from edge import create_app
from edge.db import connect
from edge.learning import paths

class LearningTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.app=create_app({'TESTING':True,'DATA_DIR':Path(self.temp.name)})
        self.teacher=self.app.test_client();self.first=self.app.test_client();self.second=self.app.test_client()
        with closing(connect(self.app.config['DATABASE'])) as db,db:
            db.execute('INSERT INTO admin VALUES(1,?)',(generate_password_hash('teacher-test-123'),))
        self.post(self.teacher,'/admin/login',{'password':'teacher-test-123'})
        self.post(self.teacher,'/onboarding/teacher',{})
        for name in ['First','Second']:
            self.post(self.teacher,'/admin/assignments',{'action':'learner','name':name,'pin':'4729'})
        with closing(connect(self.app.config['DATABASE'])) as db:
            self.learners=db.execute('SELECT * FROM learners ORDER BY id').fetchall()
        for client,learner in zip([self.first,self.second],self.learners):
            self.post(client,'/student',{'code':learner['code'],'pin':'4729'})
            self.post(client,'/onboarding/student',{})

    def post(self,client,url,data):
        client.get('/')
        with client.session_transaction() as s:csrf=s['csrf']
        return client.post(url,data={**data,'csrf':csrf})

    def assign(self,who=None,target='/path/fractions'):
        return self.post(self.teacher,'/admin/assignments',dict(action='assign',learner=str(who or self.learners[0]['id']),target=target,due='2026-09-20',instructions='Draw and explain two equivalent fractions.'))

    def test_assignment_isolation_and_review(self):
        self.assign()
        self.assertIn(b'Due 2026-09-20',self.first.get('/student').data)
        self.assertNotIn(b'Due 2026-09-20',self.second.get('/student').data)
        self.assertEqual(self.post(self.second,'/student/assignment/1',{'submission':'This is another learner trying to submit.'}).status_code,404)
        self.post(self.first,'/student/assignment/1',{'submission':'I used two fourths and one half of the same whole.'})
        self.assertIn(b'I used two fourths',self.teacher.get('/admin/assignments').data)
        self.post(self.teacher,'/admin/assignments',dict(action='review',assignment='1',outcome='reviewed',feedback='Good comparison of the same whole.'))
        self.assertIn(b'Good comparison',self.first.get('/student').data)
        self.assertNotIn(b'Good comparison',self.second.get('/student').data)

    def test_teacher_authorization_csrf_and_target_validation(self):
        self.assertEqual(self.first.get('/admin/assignments').status_code,302)
        self.assertEqual(self.first.post('/student/logout').status_code,400)
        self.assign(target='https://example.com/evil')
        self.post(self.teacher,'/admin/assignments',dict(action='assign',learner='all',target='/path/fractions',due='not-a-date'))
        with closing(connect(self.app.config['DATABASE'])) as db:self.assertEqual(db.execute('SELECT count(*) FROM assignments').fetchone()[0],0)

    def test_all_current_learners_and_persistence(self):
        self.assign(who='all')
        app2=create_app({'TESTING':True,'DATA_DIR':Path(self.temp.name)})
        with closing(connect(app2.config['DATABASE'])) as db:self.assertEqual(db.execute('SELECT count(*) FROM assignments').fetchone()[0],2)

    def test_pin_reset_revokes_profile_session(self):
        self.post(self.teacher,'/admin/assignments',dict(action='reset-pin',learner=self.learners[0]['id'],pin='5821'))
        self.assertNotIn(b'Hello, First.',self.first.get('/student').data)
        self.post(self.first,'/student',dict(code=self.learners[0]['code'],pin='5821'))
        self.assertIn(b'Hello, First.',self.first.get('/student').data)

    def test_pin_rate_limit(self):
        client=self.app.test_client()
        for _ in range(5):self.post(client,'/student',dict(code=self.learners[0]['code'],pin='1111'))
        self.post(client,'/student',dict(code=self.learners[0]['code'],pin='4729'))
        self.assertNotIn(b'Hello, First.',client.get('/student').data)

    def test_progress_is_individual_and_checks_are_server_validated(self):
        route='/path/fractions/equal-parts'
        self.post(self.first,route,{'q0':'0','q1':'I compared two different arrangements using paper pieces.'})
        with closing(connect(self.app.config['DATABASE'])) as db:self.assertIsNone(db.execute('SELECT completed FROM learning_progress').fetchone()[0])
        self.post(self.first,route,{'q0':'1','q1':'I compared equal quarters with unequal pieces and checked their sizes.'})
        with closing(connect(self.app.config['DATABASE'])) as db:
            row=db.execute('SELECT * FROM learning_progress').fetchone();self.assertIsNotNone(row['completed']);self.assertEqual(row['learner_id'],self.learners[0]['id'])
        self.assertNotIn(b'I compared equal quarters',self.second.get(route).data)
        self.assertIn(b'1 of 5 suggested weekly lessons', self.first.get('/student').data)
        self.assertIn(b'0 of 5 suggested weekly lessons', self.second.get('/student').data)

    def test_every_path_and_lesson_loads_without_network(self):
        with patch.object(socket.socket,'connect',side_effect=AssertionError('Network during lesson')):
            for p in paths():
                self.assertEqual(self.first.get('/path/'+p['id']).status_code,200)
                for l in p['lessons']:
                    self.assertEqual(self.first.get('/path/'+p['id']+'/'+l['id']).status_code,200)
            self.assertEqual(self.first.get('/collections').status_code,200)

    def test_simulation_isolation_and_local_media(self):
        sim=self.first.get('/simulation/fractions-sim')
        self.assertEqual(sim.status_code,200)
        self.assertIn("sandbox allow-scripts",sim.headers['Content-Security-Policy'])
        self.assertIn("connect-src 'none'",sim.headers['Content-Security-Policy'])
        sim.close()
        self.assertNotIn("unsafe-inline",self.first.get('/student').headers['Content-Security-Policy'])
        self.assertEqual(self.first.get('/simulation/missing').status_code,404)
        media=self.first.get('/static/learning-media/fractions-video.mp4',headers={'Range':'bytes=0-99'})
        self.assertEqual(media.status_code,206)
        media.close()

    def test_gdl_question_import(self):
        p=next(p for p in paths() if p['id']=='early-math')
        self.assertEqual(len(p['lessons'][1]['checks']),7)
        self.assertEqual(self.first.get('/collection/gdl-add').status_code,200)
