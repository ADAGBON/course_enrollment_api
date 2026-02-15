import pytest
from fastapi.testclient import TestClient
from main import app
from app import database

@pytest.fixture(autouse=True)
def reset_db():
    """Reset database before each test"""
    database.reset_database()
    yield
    database.reset_database()

@pytest.fixture
def client():
    """Create test client"""
    return TestClient(app)

@pytest.fixture
def sample_student():
    """Create a sample student user"""
    return {
        "name": "John Doe",
        "email": "john@example.com",
        "role": "student"
    }

@pytest.fixture
def sample_admin():
    """Create a sample admin user"""
    return {
        "name": "Admin User",
        "email": "admin@example.com",
        "role": "admin"
    }

@pytest.fixture
def sample_course():
    """Create a sample course"""
    return {
        "title": "Introduction to Python",
        "code": "CS101"
    }
