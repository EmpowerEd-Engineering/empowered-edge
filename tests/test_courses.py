import socket
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from edge import create_app
from edge.courses import COURSES

class CourseTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.app = create_app({'TESTING': True, 'DATA_DIR': Path(self.temp.name)})
        self.client = self.app.test_client()
        with self.client.session_transaction() as state:
            state['edge_access'] = 'guest'

    def test_course_and_flagship_lesson_render(self):
        for path in ['/learn', '/course/electricity-circuits', '/course/electricity-circuits/lesson/bird-on-wire']:
            response = self.client.get(path)
            self.assertEqual(response.status_code, 200, path)
            response.close()
        course = self.client.get('/course/electricity-circuits').data
        self.assertIn(b'Why can a bird sit on one wire?', course)
        self.assertIn(b'charge', course)
        lesson = self.client.get('/course/electricity-circuits/lesson/bird-on-wire').data
        for marker in [b'simulation-frame', b'Check & explain', b'potential', b'name="q1"']:
            self.assertIn(marker, lesson)

    def test_unknown_course_and_lesson_are_404(self):
        self.assertEqual(self.client.get('/course/missing').status_code, 404)
        self.assertEqual(self.client.get('/course/electricity-circuits/lesson/missing').status_code, 404)

    def test_pages_are_offline_safe(self):
        with patch.object(socket.socket, 'connect', side_effect=AssertionError('Outbound network')):
            for path in ['/course/electricity-circuits', '/course/electricity-circuits/lesson/bird-on-wire']:
                self.assertEqual(self.client.get(path).status_code, 200)

    def test_course_data_has_progression_and_scenes(self):
        course = COURSES[0]
        self.assertEqual([item['id'] for item in course['lessons']][:3], ['charge','voltage','current'])
        self.assertEqual(course['flagship']['scenes'], ['prediction','explore','discovery','explanation','application','reflection'])
