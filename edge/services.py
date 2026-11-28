"""Replaceable tutor and hardware interfaces. No network clients."""
import re
import shutil
import time
from pathlib import Path
from typing import Protocol
from .db import search


class TutorProvider(Protocol):
    def answer(self, question: str, db, fts: bool, mode: str) -> dict: ...


class DemoTutor:
    name = 'Demo Tutor Mode'

    def answer(self, question, db, fts, mode='explain'):
        ignored = {'what', 'how', 'the', 'is', 'a', 'an', 'can', 'you', 'me', 'about', 'please', 'explain', 'help', 'do', 'to', 'and', 'i', 'of', 'work', 'works', 'does', 'are', 'understand', 'tell', 'would', 'could', 'should', 'it'}
        terms = ' '.join(w for w in re.findall(r'\w+', question.lower()) if w not in ignored)
        matches = search(db, terms, fts)
        lessons = [r for r in matches if r['body']]
        if not lessons:
            return {'text': 'I could not match that to a local lesson. Try fractions, water, evidence, maps, algorithms, planning, or a dictionary. What part would you like to explore?', 'resources': []}
        r = lessons[0]
        paragraphs = r['body'].split('\n\n')
        if mode == 'hint':
            text = next((p for p in paragraphs if p.startswith('Hint:')), 'Hint: Start with one small example from this lesson. What do you already know?')
        elif mode == 'question':
            text = next((p for p in paragraphs if p.startswith('Try:')), 'What could you try first? Explain your reasoning to a friend.')
        else:
            text = paragraphs[0] + '\n\n' + next((p for p in paragraphs if p.startswith('Example:')), '')
        return {'text': text, 'resources': [{'id': r['id'], 'title': r['title']} ]}


class DeviceService:
    def __init__(self):
        self.started = time.monotonic()

    def read(self, data_dir, device_id):
        disk = shutil.disk_usage(data_dir)
        temperature = 'Unavailable'
        # Only read a known Linux thermal sensor; no subprocesses or fabricated readings.
        sensor = Path('/sys/class/thermal/thermal_zone0/temp')
        try:
            value = float(sensor.read_text().strip()) / 1000
            if -20 <= value <= 150:
                temperature = f'{value:.1f} °C (system thermal sensor)'
        except (OSError, ValueError):
            pass
        return {'device_id': device_id, 'uptime': int((time.monotonic() - self.started) / 60), 'free_gb': round(disk.free / 1024**3, 1), 'total_gb': round(disk.total / 1024**3, 1), 'temperature': temperature, 'battery': 'Unavailable', 'network_clients': 'Unavailable'}
