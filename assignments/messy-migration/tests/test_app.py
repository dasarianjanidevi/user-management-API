import pytest
from app import create_app
import json
import tempfile
import os

@pytest.fixture
def app():
    """Create application for the tests."""
    db_fd, db_path = tempfile.mkstemp()
    test_config = {
        'TESTING': True,
        'DATABASE': db_path,
        'DEBUG': True
    }
    app = create_app(test_config)
    yield app
    os.close(db_fd)
    os.unlink(db_path)

@pytest.fixture
def client(app):
    """Create test client for the tests."""
    from app.utils.database import init_db, get_db

    with app.app_context():
        db = get_db()
        init_db()  # Initialize database before each test

    with app.test_client() as test_client:
        yield test_client
        # Clean up after the test
        with app.app_context():
            db = get_db()
            db.execute("DROP TABLE IF EXISTS users")
            db.commit()

def test_home(client):
    """Test home endpoint."""
    response = client.get('/')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['status'] == 'healthy'

def test_create_user(client):
    """Test user creation."""
    user_data = {
        'name': 'Test User',
        'email': 'test@example.com',
        'password': 'password123'
    }
    response = client.post('/users', json=user_data)
    assert response.status_code == 201
    data = json.loads(response.data)
    assert data['status'] == 'success'
    assert 'user_id' in data

def test_get_user_not_found(client):
    """Test getting non-existent user."""
    response = client.get('/user/999')
    assert response.status_code == 404
    data = json.loads(response.data)
    assert data['status'] == 'error'

def test_create_user_invalid_email(client):
    """Test user creation with invalid email."""
    user_data = {
        'name': 'Test User',
        'email': 'invalid-email',
        'password': 'password123'
    }
    response = client.post('/users', json=user_data)
    assert response.status_code == 400
    data = json.loads(response.data)
    assert data['status'] == 'error'

def test_login_invalid_credentials(client):
    """Test login with invalid credentials."""
    login_data = {
        'email': 'nonexistent@example.com',
        'password': 'wrongpassword'
    }
    response = client.post('/login', json=login_data)
    assert response.status_code == 401  # Unauthorized is the correct status code for invalid credentials
    data = json.loads(response.data)
    assert data['status'] == 'error'
