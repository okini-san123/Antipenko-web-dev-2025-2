import pytest
from flask import url_for, get_flashed_messages
from urllib.parse import urlparse, parse_qs
from ..app import app, users

@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False
    with app.test_client() as client:
        with app.app_context():
            yield client

def test_visit_counter_increment(client):
    response = client.get('/visits')
    assert '1 раз'.encode('utf-8') in response.data
    
    response = client.get('/visits')
    assert '2 раз'.encode('utf-8') in response.data

def test_visit_counter_per_user(client):
    client.get('/visits')
    response = client.get('/visits')
    assert '2 раз'.encode('utf-8') in response.data

    new_client = app.test_client()
    response = new_client.get('/visits')
    assert '1 раз'.encode('utf-8') in response.data

def test_successful_login_redirect(client):
    response = client.post('/login', data={
        'username': 'user',
        'password': 'qwerty'
    }, follow_redirects=True)
    
    assert response.request.path == url_for('index')
    assert 'Вы успешно вошли!'.encode('utf-8') in response.data

def test_failed_login_message(client):
    response = client.post('/login', data={
        'username': 'user',
        'password': 'wrong'
    }, follow_redirects=True)
    
    assert response.status_code == 200
    assert 'Неверные учетные данные'.encode('utf-8') in response.data

def test_redirect_to_target_after_login(client):
    client.get('/secret', follow_redirects=False)
    
    response = client.post('/login?next=/secret', data={
        'username': 'user',
        'password': 'qwerty'
    }, follow_redirects=False)
    
    assert response.location.endswith('/secret')

def test_secret_page_access_authenticated(client):
    client.post('/login', data={'username': 'user', 'password': 'qwerty'})
    response = client.get('/secret')
    assert response.status_code == 200
    assert 'Секретная страница'.encode('utf-8') in response.data

def test_secret_page_redirect_anonymous(client):
    response = client.get('/secret', follow_redirects=True)
    assert response.request.path == url_for('login')
    messages = [msg for category, msg in get_flashed_messages(with_categories=True)]
    assert 'Для доступа необходимо войти' in messages


def test_remember_me_cookie(client):
    response = client.post('/login', data={
        'username': 'user',
        'password': 'qwerty',
        'remember': 'on'
    })
    
    set_cookie_header = response.headers.get('Set-Cookie', '')
    assert 'remember_token' in set_cookie_header
    assert 'Expires=' in set_cookie_header

def test_navbar_links_authenticated(client):
    client.post('/login', data={'username': 'user', 'password': 'qwerty'})
    response = client.get('/')
    
    assert b'href="/secret"' in response.data
    assert b'href="/logout"' in response.data
    assert b'href="/login"' not in response.data

def test_navbar_links_anonymous(client):
    response = client.get('/')
    
    assert b'href="/login"' in response.data
    assert b'href="/secret"' not in response.data
    assert b'href="/logout"' not in response.data