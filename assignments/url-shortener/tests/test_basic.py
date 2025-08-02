import pytest
from app.main import app
from app.models.url import init_db
import json

@pytest.fixture
def client():
    app.config['TESTING'] = True
    # Use in-memory database for testing
    app.config['DATABASE'] = ':memory:'
    init_db()
    
    with app.test_client() as client:
        yield client

def test_health_check(client):
    """Test health check endpoint."""
    response = client.get('/')
    assert response.status_code == 200
    data = response.get_json()
    assert data['status'] == 'healthy'
    assert data['service'] == 'URL Shortener API'

def test_shorten_url(client):
    """Test URL shortening."""
    response = client.post('/api/shorten', json={
        'url': 'https://www.example.com/very/long/url'
    })
    assert response.status_code == 201
    data = json.loads(response.data)
    assert len(data['short_code']) == 6
    assert 'short_url' in data
    assert data['original_url'] == 'https://www.example.com/very/long/url'

def test_shorten_invalid_url(client):
    """Test shortening invalid URL."""
    response = client.post('/api/shorten', json={
        'url': 'not-a-valid-url'
    })
    assert response.status_code == 400
    data = json.loads(response.data)
    assert 'error' in data

def test_redirect_url(client):
    """Test URL redirection."""
    # First create a shortened URL
    create_response = client.post('/api/shorten', json={
        'url': 'https://www.example.com'
    })
    data = json.loads(create_response.data)
    short_code = data['short_code']
    
    # Test redirection
    response = client.get(f'/{short_code}')
    assert response.status_code == 302
    assert response.headers['Location'] == 'https://www.example.com'

def test_get_url_stats(client):
    """Test URL statistics."""
    # First create a shortened URL
    create_response = client.post('/api/shorten', json={
        'url': 'https://www.example.com'
    })
    data = json.loads(create_response.data)
    short_code = data['short_code']
    
    # Visit the URL to increment counter
    client.get(f'/{short_code}')
    
    # Check stats
    response = client.get(f'/api/stats/{short_code}')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['clicks'] == 1
    assert data['url'] == 'https://www.example.com'