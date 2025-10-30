import sys
import os
import pytest
from datetime import datetime
from flask import template_rendered
from contextlib import contextmanager


project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

from app import app as application

@pytest.fixture
def app():
    application.config['TESTING'] = True
    return application

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture
@contextmanager
def captured_templates(app):
    recorded = []
    def record(sender, template, context, **extra):
        recorded.append((template, context))
    template_rendered.connect(record, app)
    try:
        yield recorded
    finally:
        template_rendered.disconnect(record, app)

@pytest.fixture
def posts_list():
    return [
        {
            'title': 'Заголовок поста',
            'text': 'Текст поста',
            'author': 'Иванов Иван Иванович',
            'date': datetime(2025, 3, 10),
            'image_id': '123.jpg',
            'comments': [
                {
                    'author': 'Тестовый автор',
                    'text': 'Тестовый комментарий',
                    'replies': []
                }
            ]
        }
    ]