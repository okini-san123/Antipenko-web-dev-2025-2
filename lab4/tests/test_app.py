import pytest
from flask import url_for, get_flashed_messages
from flask_login import current_user
from app import create_app
from models.models import db, User, Role
from auth.forms import LoginForm
from users.forms import password_validator, ChangePasswordForm
from wtforms.validators import ValidationError

@pytest.fixture(scope='module')
def app():
    app = create_app()
    app.config.update({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
        'WTF_CSRF_ENABLED': False,
        'SERVER_NAME': 'localhost.test',
        'APPLICATION_ROOT': '/',
        'PREFERRED_URL_SCHEME': 'http'
    })
    
    with app.app_context():
        db.create_all()
        
        roles = ['admin', 'user']
        for role_name in roles:
            if not Role.query.filter_by(name=role_name).first():
                db.session.add(Role(name=role_name))
        
        test_users = [
            {
                'login': 'admin',
                'password': 'correct',
                'first_name': 'Admin',
                'last_name': 'User',
                'role_id': 1
            },
            {
                'login': 'testuser',
                'password': 'Testpass123',
                'first_name': 'Test',
                'last_name': 'User',
                'role_id': 2
            }
        ]
        
        for user_data in test_users:
            if not User.query.filter_by(login=user_data['login']).first():
                user = User(
                    login=user_data['login'],
                    first_name=user_data['first_name'],
                    last_name=user_data['last_name'],
                    role_id=user_data['role_id']
                )
                user.set_password(user_data['password'])
                db.session.add(user)
        
        db.session.commit()
    
    yield app
    
    with app.app_context():
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture
def auth_client(client):
    with client.application.test_request_context():
        client.post(
            url_for('auth.login'),
            data={'login': 'admin', 'password': 'correct'},
            follow_redirects=True
        )
    return client

# Тесты аутентификации
@pytest.mark.parametrize("credentials,expected_status", [
    ({'login': 'wrong', 'password': 'wrong'}, 401),
    ({'login': 'admin', 'password': 'wrong'}, 401),
    ({'login': 'admin', 'password': 'correct'}, 302),
])
def test_login_route(client, credentials, expected_status):
    with client.application.app_context():
        response = client.post(
            url_for('auth.login'),
            data=credentials,
            follow_redirects=False
        )
        assert response.status_code == expected_status

# Тесты управления пользователями
def test_user_creation_checks_db(auth_client):
    with auth_client.application.test_request_context():
        initial_count = User.query.count()

        response = auth_client.get(url_for('users.create_user'))
        csrf_token = response.get_data(as_text=True).split('name="csrf_token" value="')[1].split('"')[0]

        response = auth_client.post(
            url_for('users.create_user'),
            data={
                'login': 'newuser',
                'password': 'ValidPass123!',
                'first_name': 'Test',
                'last_name': 'User',
                'middle_name': 'Middle',
                'role_id': 2,
                'csrf_token': csrf_token
            },
            follow_redirects=True
        )
        assert response.status_code == 200
        assert User.query.count() == initial_count + 1

        new_user = User.query.filter_by(login='newuser').first()
        assert new_user is not None
        assert new_user.first_name == 'Test'
        assert new_user.middle_name == 'Middle'
        assert new_user.role_id == 2

def test_create_user_invalid_data(auth_client):
    with auth_client.application.test_request_context():
        initial_count = User.query.count()
        
        response = auth_client.post(
            url_for('users.create_user'),
            data={
                'login': 'usr',
                'password': 'ValidPass123!',
                'first_name': 'Test',
                'last_name': 'User',
                'role_id': 2
            }
        )
        content = response.get_data(as_text=True)
        assert 'Длина 5-20 символов' in content
        assert User.query.count() == initial_count

@pytest.mark.parametrize("user_id,expected_status,expected_data", [
    (1, 200, ['Admin', 'User', 'admin']),
    (999, 404, None)
])
def test_view_user_details(client, user_id, expected_status, expected_data):
    with client.application.app_context():
        response = client.get(url_for('users.view_user', user_id=user_id))
        assert response.status_code == expected_status
        if expected_data:
            content = response.get_data(as_text=True)
            for data in expected_data:
                assert data in content

def test_edit_user_updates_db(auth_client):
    with auth_client.application.test_request_context():
        user = User.query.filter_by(login='testuser').first()
        
        auth_client.post(
            url_for('users.edit_user', user_id=user.id),
            data={
                'first_name': 'Updated',
                'last_name': 'User',
                'middle_name': 'Test',
                'role_id': 1
            }
        )
        
        updated_user = User.query.get(user.id)
        assert updated_user.first_name == 'Updated'
        assert updated_user.middle_name == 'Test'
        assert updated_user.role_id == 1

def test_edit_nonexistent_user(auth_client):
    with auth_client.application.test_request_context():
        response = auth_client.post(
            url_for('users.edit_user', user_id=999),
            data={'first_name': 'Test'},
            follow_redirects=True
        )
        assert response.status_code == 404

@pytest.mark.parametrize("user_id,expected_count_change,expected_status", [
    (2, -1, 404),
    (999, 0, 404)
])
def test_delete_user_from_db(auth_client, user_id, expected_count_change, expected_status):
    with auth_client.application.test_request_context():
        initial_count = User.query.count()
        auth_client.post(url_for('users.delete_user', user_id=user_id))
        assert User.query.count() == initial_count + expected_count_change
        
        response = auth_client.get(url_for('users.view_user', user_id=user_id))
        assert response.status_code == expected_status

# Тесты смены пароля
def test_password_change_checks_db(auth_client):
    with auth_client.application.test_request_context():
        user = User.query.filter_by(login='admin').first()
        old_hash = user.password_hash
        
        auth_client.post(
            url_for('users.change_password'),
            data={
                'old_password': 'correct',
                'new_password': 'NewValidPass123!',
                'confirm_password': 'NewValidPass123!'
            }
        )
        
        updated_user = User.query.get(user.id)
        assert updated_user.password_hash != old_hash
        assert updated_user.check_password('NewValidPass123!')
        assert not updated_user.check_password('correct')

# Тесты безопасности
def test_unauthorized_access(client):
    routes = [
        ('users.create_user', 'GET'),
        ('users.edit_user', 'GET', {'user_id': 1}),
        ('users.delete_user', 'POST', {'user_id': 1}),
        ('users.change_password', 'GET')
    ]
    
    for route in routes:
        endpoint = route[0]
        method = route[1]
        kwargs = route[2] if len(route) > 2 else {}
        
        with client.application.app_context():
            if method == 'GET':
                response = client.get(url_for(endpoint, **kwargs))
            else:
                response = client.post(url_for(endpoint, **kwargs))
            
            assert response.status_code == 302
            assert '/login' in response.location

# Тесты валидации пароля
@pytest.mark.parametrize("password,expected_error", [
    ('short', 'Длина должна быть 8-128 символов'),
    ('NOPASSWORD', 'Нужна минимум 1 строчная буква'),
    ('nopassword', 'Нужна минимум 1 заглавная буква'),
    ('NoPass!', 'Требуется минимум 1 цифра'),
    ('Пароль123!', 'Содержит запрещенные символы')
])
def test_password_validation(password, expected_error, app):
    with app.app_context():
        form = ChangePasswordForm()
        form.new_password.data = password
        try:
            password_validator(form, form.new_password)
        except ValidationError as e:
            assert expected_error in str(e)