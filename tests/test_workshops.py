import json
import socket
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from edge import create_app
from edge.workshops import WORKSHOPS

class WorkshopTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.app = create_app({'TESTING':True, 'DATA_DIR':Path(self.temp.name)})
        self.client = self.app.test_client()
        with self.client.session_transaction() as state:
            state['edge_access'] = 'guest'

    def test_workshops_and_reference_are_available_offline(self):
        with patch.object(socket.socket, 'connect', side_effect=AssertionError('Outbound network')):
            for path in ['/learn','/reference/python','/reference/python/license','/reference/python/download'] + ['/workshop/' + w['slug'] for w in WORKSHOPS]:
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200, path)
                response.close()
        self.assertEqual(self.client.get('/workshop/unknown').status_code,404)
        self.assertEqual(self.client.get('/admin/learning-guide').status_code,302)

    def test_arabic_and_safe_rendering(self):
        page = self.client.get('/workshop/check-information?lang=ar').data.decode()
        self.assertIn('dir="rtl"', page)
        self.assertIn('توقّف',page)
        self.assertIn('data-language="ar"',page)
        english_only = self.client.get('/workshop/webpage-studio?lang=ar').data.decode()
        self.assertIn('data-language="en"',english_only)
        self.assertIn('&lt;h1&gt;',english_only)
        self.assertNotIn('<h1>My learning corner</h1>',english_only)

    def test_search_includes_workshop_and_reference(self):
        self.client.get('/')
        with self.client.session_transaction() as session:
            csrf = session['csrf']
        response = self.client.post('/search',data={'q':'webpage','csrf':csrf})
        self.assertIn(b'/workshop/webpage-studio',response.data)
        response = self.client.post('/search',data={'q':'Python','csrf':csrf})
        self.assertIn(b'/reference/python',response.data)
        response = self.client.post('/search',data={'q':'تحقّق','csrf':csrf})
        self.assertIn(b'/workshop/check-information?lang=ar',response.data)

    def test_reference_attribution_and_license_present(self):
        reference = self.client.get('/reference/python/download')
        self.assertIn(b'attachment', reference.headers['Content-Disposition'].encode())
        self.assertIn(b'Python Software Foundation',reference.data)
        self.assertIn(b'>>>',reference.data)
        reference.close()
        license_page = self.client.get('/reference/python/license')
        self.assertIn(b'PYTHON SOFTWARE FOUNDATION LICENSE VERSION 2',license_page.data)
        license_page.close()
