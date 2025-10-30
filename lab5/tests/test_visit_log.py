from models.models import User, VisitLog

def test_visit_logging(test_client):
    test_client.post('/login', data={'login': 'admin', 'password': 'adminpass'})
    test_client.get('/')
    with test_client.application.app_context():
        log = VisitLog.query.filter_by(path='/').first()
        assert log is not None
        assert log.user_id == 1

def test_visit_log_export(test_client):
    test_client.post('/login', data={
        'login': 'admin',
        'password': 'adminpass'
    })
    
    response = test_client.get('/visit-log/by-page/export')
    assert response.status_code == 200
    assert 'text/csv' in response.headers['Content-Type']
    assert 'visits_by_page.csv' in response.headers['Content-Disposition']