import pytest
from fastapi import status

def test_create_user(client, sample_student):
    """Test creating a user"""
    response = client.post("/users/", json=sample_student)
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["name"] == sample_student["name"]
    assert data["email"] == sample_student["email"]
    assert data["role"] == sample_student["role"]
    assert "id" in data

def test_create_user_empty_name(client):
    """Test creating a user with empty name"""
    user = {"name": "", "email": "test@example.com", "role": "student"}
    response = client.post("/users/", json=user)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

def test_create_user_invalid_email(client):
    """Test creating a user with invalid email"""
    user = {"name": "Test User", "email": "invalid-email", "role": "student"}
    response = client.post("/users/", json=user)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

def test_create_user_invalid_role(client):
    """Test creating a user with invalid role"""
    user = {"name": "Test User", "email": "test@example.com", "role": "teacher"}
    response = client.post("/users/", json=user)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

def test_get_all_users(client, sample_student, sample_admin):
    """Test retrieving all users"""
    # Create users
    client.post("/users/", json=sample_student)
    client.post("/users/", json=sample_admin)
    
    response = client.get("/users/")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data) == 2

def test_get_user_by_id(client, sample_student):
    """Test retrieving a user by ID"""
    create_response = client.post("/users/", json=sample_student)
    user_id = create_response.json()["id"]
    
    response = client.get(f"/users/{user_id}")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["id"] == user_id
    assert data["name"] == sample_student["name"]

def test_get_user_by_id_not_found(client):
    """Test retrieving a non-existent user"""
    response = client.get("/users/999")
    assert response.status_code == status.HTTP_404_NOT_FOUND
