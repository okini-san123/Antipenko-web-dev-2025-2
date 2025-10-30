import pytest
from ..app import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_url_params_display_all_parameters(client):
    response = client.get('/params?name=Test&age=30')
    assert response.status_code == 200
    assert 'name' in response.text
    assert 'Test' in response.text
    assert 'age' in response.text
    assert '30' in response.text

def test_url_params_no_parameters_shows_warning(client):
    response = client.get('/params')
    assert 'Нет параметров в URL' in response.text

def test_request_headers_display_all_headers(client):
    headers = {'User-Agent': 'TestAgent', 'Accept-Language': 'ru-RU'}
    response = client.get('/headers', headers=headers)
    assert 'User-Agent' in response.text
    assert 'TestAgent' in response.text
    assert 'Accept-Language' in response.text
    assert 'ru-RU' in response.text

def test_cookies_set_and_delete(client):
    response = client.get('/cookies')
    assert 'flask_cookie' in response.headers.get('Set-Cookie', '')
    assert 'установлен' in response.text
    response = client.get('/cookies')
    assert 'flask_cookie=;' in response.headers.get('Set-Cookie', '')
    assert 'удалён' in response.text

def test_cookies_table_contents(client):
    client.set_cookie('test_cookie', 'test_value')
    response = client.get('/cookies')
    assert 'test_cookie' in response.text
    assert 'test_value' in response.text

def test_form_submission_display_data(client):
    data = {'username': 'test_user', 'password': 'secret'}
    response = client.post('/form', data=data)
    assert 'test_user' in response.text
    assert 'secret' in response.text

def test_empty_form_submission(client):
    response = client.post('/form')
    assert 'Отправленные данные:' not in response.text

@pytest.mark.parametrize('input,error', [
    ('abc!123', 'invalid_chars'),
    ('+7 (999) 123-45-67', None),
    ('123', 'invalid_length'),
    ('81234567890', None),
    ('+1-234-567-8901', 'invalid_length')
])
def test_phone_validation_cases(client, input, error):
    response = client.post('/phone', data={'phone': input})
    
    if error:
        assert 'is-invalid' in response.text
        assert 'invalid-feedback' in response.text
        if error == 'invalid_chars':
            assert 'Недопустимые символы' in response.text
        elif error == 'invalid_length':
            assert 'Неправильное количество' in response.text
    else:
        assert 'display-6' in response.text
        assert 'is-invalid' not in response.text

def test_phone_formatting_correct(client):
    test_cases = [
        ('81234567890', '8-123-456-78-90'),
        ('1234567890', '8-123-456-78-90'),
        ('8(999)111-22-33', '8-999-111-22-33'),
        ('+7 (999) 123-45-67', '8-999-123-45-67')
    ]
    
    for input, expected in test_cases:
        response = client.post('/phone', data={'phone': input})
        assert expected in response.text

def test_phone_error_classes_bootstrap(client):
    response = client.post('/phone', data={'phone': 'invalid'})
    assert 'is-invalid' in response.text
    assert 'invalid-feedback' in response.text

def test_phone_success_formatting(client):
    response = client.post('/phone', data={'phone': '8-999-123-45-67'})
    assert '8-999-123-45-67' in response.text
    assert 'card-text' in response.text