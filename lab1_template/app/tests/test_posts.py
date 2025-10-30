import pytest
from datetime import datetime
import re

def test_posts_index(client):
    response = client.get("/posts")
    assert response.status_code == 200
    assert "Последние посты" in response.text

def test_posts_index_template(client, captured_templates, mocker, posts_list):
    with captured_templates as templates:
        mocker.patch(
            "app.posts_list",
            return_value=posts_list,
            autospec=True
        )
        
        _ = client.get('/posts')
        assert len(templates) == 1
        template, context = templates[0]
        assert template.name == 'posts.html'
        assert context['title'] == 'Посты'
        assert len(context['posts']) == 1

def test_post_template_used(client, captured_templates):
    with captured_templates as templates:
        client.get('/posts/0')
        assert len(templates) == 1
        assert templates[0][0].name == 'post.html'

def test_post_contains_correct_data(client, mocker):
    mock_post = {
        'title': 'Тестовый заголовок',
        'author': 'Иванов Иван Иванович',
        'text': 'Тестовый текст',
        'date': datetime(2023, 1, 1),
        'image_id': '123.jpg',
        'comments': []
    }
    
    mocker.patch("app.posts_list", return_value=[mock_post])
    mocker.patch("app.images_ids", ["123"])

    response = client.get('/posts/0')
    content = response.data.decode()
    
    assert mock_post['title'] in content
    assert mock_post['author'] in content
    assert mock_post['text'] in content

def test_post_date_format(client, posts_list):
    response = client.get('/posts/0')
    content = response.data.decode()
    
    #DD.MM.YYYY HH:MM
    assert re.search(r'\d{2}\.\d{2}\.\d{4} \d{2}:\d{2}', content) is not None

def test_nonexistent_post_404(client):
    response = client.get('/posts/999')
    assert response.status_code == 404

def test_post_comment_form(client):
    response = client.get('/posts/0')
    content = response.data.decode()
    
    assert 'Оставьте комментарий' in content
    assert '<form' in content
    assert 'textarea' in content
    assert 'Отправить' in content

def test_base_template_footer(client):
    response = client.get('/posts/0')
    content = response.data.decode()
    
    assert 'Антипенко Сергей Алексеевич' in content
    assert '231-3213' in content

def test_post_image_display(client, mocker):
    mock_post = {
        'title': 'Тестовый заголовок',
        'author': 'Тестовый автор',
        'text': 'Тестовый текст',
        'date': datetime(2023, 1, 1),
        'image_id': '123.jpg',
        'comments': []
    }
    
    mocker.patch("app.posts_list", return_value=[mock_post])
    mocker.patch("app.images_ids", ["123"])
    response = client.get('/posts/0')
    content = response.data.decode()
    assert f'src="/static/images/{mock_post["image_id"]}"' in content

def test_multiple_posts(client, mocker):
    mock_posts = [
        {'title': f'Post {i}', 'text': 'Text', 'author': 'Author', 
         'date': datetime(2025, 3, 10), 'image_id': f'{i}.jpg', 'comments': []}
        for i in range(3)
    ]
    mocker.patch("app.posts_list", return_value=mock_posts)
    
    for i in range(3):
        response = client.get(f'/posts/{i}')
        assert response.status_code == 200
        assert f'Post {i}' in response.data.decode()

def test_comment_structure(client, mocker):
    mock_post = {
        'title': 'Test Post',
        'text': 'Test Content',
        'author': 'Test Author',
        'date': datetime(2024, 5, 20),
        'image_id': 'test.jpg',
        'comments': [
            {
                'author': 'User1',
                'text': 'Comment1',
                'replies': [
                    {'author': 'User2', 'text': 'Reply1'}
                ]
            }
        ]
    }
    mocker.patch("app.posts_list", return_value=[mock_post])
    
    response = client.get('/posts/0')
    content = response.data.decode()
    assert 'User1' in content
    assert 'ms-4' in content  

def test_index_template(client, captured_templates):
    with captured_templates as templates:
        client.get('/')
        assert templates[0][0].name == 'index.html'

def test_about_template(client, captured_templates):
    with captured_templates as templates:
        client.get('/about')
        assert templates[0][0].name == 'about.html'

def test_post_metadata_presence(client):
    response = client.get('/posts/0')
    content = response.data.decode()
    
    assert 'bi-person' in content  
    assert 'bi-clock' in content   

def test_post_pagination(client, mocker):
    mock_posts = [
        {
            'title': f'Post {i}',
            'text': f'Content {i}',
            'author': f'Author {i}',
            'date': datetime(2025, 3, 10),
            'image_id': f'{i}.jpg',
            'comments': []
        }
        for i in range(3)
    ]
    mocker.patch("app.posts_list", return_value=mock_posts)
    
    response = client.get('/posts')
    content = response.data.decode()
    for i in range(3):
        assert f'Post {i}' in content
        assert f'Content {i}'[:100] in content  

def test_comment_count(client, mocker):
    mock_post = {
        'title': 'Test Post',
        'text': 'Test Content',
        'author': 'Test Author',
        'date': datetime(2024, 5, 20),
        'image_id': 'test.jpg',
        'comments': [
            {'author': 'User1', 'text': 'Comment1'},
            {'author': 'User2', 'text': 'Comment2'},
            {'author': 'User3', 'text': 'Comment3'}
        ]
    }
    mocker.patch("app.posts_list", return_value=[mock_post])
    
    response = client.get('/posts/0')
    content = response.data.decode()
    
    assert f"Комментарии ({len(mock_post['comments'])})" in content