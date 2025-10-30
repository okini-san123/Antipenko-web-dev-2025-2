from models.models import User, VisitLog

def test_user_creation(test_client):
    with test_client.application.app_context():
        user = User.query.filter_by(login='admin').first()
        assert user is not None
        assert user.check_password('adminpass') is True
        assert user.role.name == 'Администратор'

def test_password_hashing():
    user = User()
    user.set_password('Test123!')
    assert user.password_hash != 'Test123!'
    assert user.check_password('Test123!') is True
    assert user.check_password('Wrong') is False

def test_logout_creates_visit_log(test_client):
    test_client.post(
        '/login',
        data={'login': 'admin', 'password': 'adminpass'},
        follow_redirects=True
    )
    response = test_client.get('/logout', follow_redirects=True)
    assert response.status_code == 200
    with test_client.application.app_context():
        log = VisitLog.query.filter_by(path='/logout').first()
        assert log is not None
        assert log.user_id == 1  
        assert log.path == '/logout'