"""Small, data-driven course routes for the offline learning layer."""
import json
from copy import deepcopy
from pathlib import Path
from flask import Blueprint, abort, render_template, current_app

ROOT = Path(__file__).resolve().parent.parent
COURSES = json.loads((ROOT / 'content' / 'courses.json').read_text(encoding='utf-8'))
bp = Blueprint('courses', __name__)

def get_course(course_id):
    return next((deepcopy(course) for course in COURSES if course['id'] == course_id), None)

@bp.get('/course/<course_id>')
def course(course_id):
    item = get_course(course_id)
    if item is None:
        abort(404)
    return current_app.view_functions['learning_path']('electricity')

@bp.get('/course/<course_id>/lesson/<lesson_id>')
def course_lesson(course_id, lesson_id):
    item = get_course(course_id)
    if item is None or item.get('flagship', {}).get('id') != lesson_id:
        abort(404)
    return current_app.view_functions['guided_lesson']('electricity', 'voltage')
