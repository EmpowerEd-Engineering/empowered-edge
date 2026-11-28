"""Local workshop routes. No accounts, synchronization, or remote runtime."""
import json
from copy import deepcopy
from pathlib import Path
from flask import Blueprint, abort, render_template, request, send_file

ROOT = Path(__file__).resolve().parent.parent
WORKSHOPS = json.loads((ROOT / 'content' / 'workshops.json').read_text(encoding='utf-8'))
bp = Blueprint('workshops', __name__)

@bp.get('/workshop/<slug>')
def workshop(slug):
    item = next((deepcopy(w) for w in WORKSHOPS if w['slug'] == slug), None)
    if item is None:
        abort(404)
    language = 'ar' if request.args.get('lang') == 'ar' and item.get('arabic') else 'en'
    if language == 'ar':
        item.update(item['arabic'])
    return render_template('workshop.html', workshop=item, workshop_lang=language)

@bp.get('/reference/python')
def python_reference():
    path = ROOT / 'content' / 'python-introduction.txt'
    if not path.exists():
        abort(404)
    return render_template('reference.html', body=path.read_text(encoding='utf-8'))

@bp.get('/reference/python/license')
def python_license():
    return send_file(ROOT / 'content' / 'python-license.txt', mimetype='text/plain')

@bp.get('/reference/python/download')
def python_download():
    return send_file(ROOT / 'content' / 'python-introduction.txt', mimetype='text/plain', as_attachment=True, download_name='EmpowerEd-Python-reference.txt')
