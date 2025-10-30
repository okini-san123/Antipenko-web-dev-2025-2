def test_login_page(test_client):
    response = test_client.get('/login')
    assert response.status_code == 200
    assert 'Логин'.encode('utf-8') in response.data  

def test_successful_login(test_client):
    response = test_client.post('/login', data={
        'login': 'admin',
        'password': 'adminpass'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert 'Admin'.encode('utf-8') in response.data 

def test_invalid_login(test_client):
    response = test_client.post('/login', data={
        'login': 'wrong',
        'password': 'wrong'
    })
    assert 'Неверные учетные данные'.encode('utf-8') in response.data  
    assert response.status_code == 401

def test_logout(test_client):
    test_client.post('/login', data={
        'login': 'admin',
        'password': 'adminpass'
    })
    response = test_client.get('/logout', follow_redirects=True)
    assert 'Логин'.encode('utf-8') in response.data  