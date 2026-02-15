import pytest
from fastapi import status

def test_enroll_student_student_only(client, sample_student, sample_course):
    """Test that only students can enroll"""
    # Create student and course
    student_response = client.post("/users/", json=sample_student)
    student_id = student_response.json()["id"]
    
    course_response = client.post("/courses/", json={"course": sample_course, "role": "admin"})
    course_id = course_response.json()["id"]
    
    # Try as admin - should fail
    enrollment_data = {"user_id": student_id, "course_id": course_id}
    response = client.post("/enrollments/", json={"enrollment": enrollment_data, "role": "admin"})
    assert response.status_code == status.HTTP_403_FORBIDDEN
    
    # Try as student - should succeed
    response = client.post("/enrollments/", json={"enrollment": enrollment_data, "role": "student"})
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["user_id"] == student_id
    assert data["course_id"] == course_id
    assert "id" in data

def test_enroll_student_not_found(client, sample_course):
    """Test enrolling a non-existent student"""
    course_response = client.post("/courses/", json={"course": sample_course, "role": "admin"})
    course_id = course_response.json()["id"]
    
    enrollment_data = {"user_id": 999, "course_id": course_id}
    response = client.post("/enrollments/", json={"enrollment": enrollment_data, "role": "student"})
    assert response.status_code == status.HTTP_404_NOT_FOUND

def test_enroll_course_not_found(client, sample_student):
    """Test enrolling in a non-existent course"""
    student_response = client.post("/users/", json=sample_student)
    student_id = student_response.json()["id"]
    
    enrollment_data = {"user_id": student_id, "course_id": 999}
    response = client.post("/enrollments/", json={"enrollment": enrollment_data, "role": "student"})
    assert response.status_code == status.HTTP_404_NOT_FOUND

def test_enroll_duplicate(client, sample_student, sample_course):
    """Test that a student cannot enroll in the same course twice"""
    # Create student and course
    student_response = client.post("/users/", json=sample_student)
    student_id = student_response.json()["id"]
    
    course_response = client.post("/courses/", json={"course": sample_course, "role": "admin"})
    course_id = course_response.json()["id"]
    
    # Enroll first time
    enrollment_data = {"user_id": student_id, "course_id": course_id}
    response = client.post("/enrollments/", json={"enrollment": enrollment_data, "role": "student"})
    assert response.status_code == status.HTTP_201_CREATED
    
    # Try to enroll again - should fail
    response = client.post("/enrollments/", json={"enrollment": enrollment_data, "role": "student"})
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "already enrolled" in response.json()["detail"].lower()

def test_deregister_student_student_only(client, sample_student, sample_course):
    """Test that only students can deregister"""
    # Create student and course
    student_response = client.post("/users/", json=sample_student)
    student_id = student_response.json()["id"]
    
    course_response = client.post("/courses/", json={"course": sample_course, "role": "admin"})
    course_id = course_response.json()["id"]
    
    # Enroll student
    enrollment_data = {"user_id": student_id, "course_id": course_id}
    enroll_response = client.post("/enrollments/", json={"enrollment": enrollment_data, "role": "student"})
    enrollment_id = enroll_response.json()["id"]
    
    # Try as admin - should fail
    response = client.request(
        "DELETE",
        f"/enrollments/{enrollment_id}",
        json={"role": "admin"}
    )
    assert response.status_code == status.HTTP_403_FORBIDDEN
    
    # Try as student - should succeed
    response = client.request(
        "DELETE",
        f"/enrollments/{enrollment_id}",
        json={"role": "student"}
    )
    assert response.status_code == status.HTTP_204_NO_CONTENT

def test_deregister_enrollment_not_found(client):
    """Test deregistering a non-existent enrollment"""
    response = client.request(
        "DELETE",
        "/enrollments/999",
        json={"role": "student"}
    )
    assert response.status_code == status.HTTP_404_NOT_FOUND

def test_get_student_enrollments(client, sample_student, sample_course):
    """Test retrieving enrollments for a specific student"""
    # Create student and course
    student_response = client.post("/users/", json=sample_student)
    student_id = student_response.json()["id"]
    
    course_response = client.post("/courses/", json={"course": sample_course, "role": "admin"})
    course_id = course_response.json()["id"]
    
    # Initially no enrollments
    response = client.get(f"/enrollments/student/{student_id}")
    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) == 0
    
    # Enroll student
    enrollment_data = {"user_id": student_id, "course_id": course_id}
    client.post("/enrollments/", json={"enrollment": enrollment_data, "role": "student"})
    
    # Now should have one enrollment
    response = client.get(f"/enrollments/student/{student_id}")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data) == 1
    assert data[0]["user_id"] == student_id
    assert data[0]["course_id"] == course_id

def test_get_student_enrollments_not_found(client):
    """Test retrieving enrollments for a non-existent student"""
    response = client.get("/enrollments/student/999")
    assert response.status_code == status.HTTP_404_NOT_FOUND

def test_get_all_enrollments_admin_only(client, sample_student, sample_course):
    """Test that only admins can retrieve all enrollments"""
    # Create student and course
    student_response = client.post("/users/", json=sample_student)
    student_id = student_response.json()["id"]
    
    course_response = client.post("/courses/", json={"course": sample_course, "role": "admin"})
    course_id = course_response.json()["id"]
    
    # Enroll student
    enrollment_data = {"user_id": student_id, "course_id": course_id}
    client.post("/enrollments/", json={"enrollment": enrollment_data, "role": "student"})
    
    # Try as student - should fail
    response = client.get("/enrollments/?role=student")
    assert response.status_code == status.HTTP_403_FORBIDDEN
    
    # Try as admin - should succeed
    response = client.get("/enrollments/?role=admin")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data) == 1

def test_get_course_enrollments_admin_only(client, sample_student, sample_course):
    """Test that only admins can retrieve course enrollments"""
    # Create student and course
    student_response = client.post("/users/", json=sample_student)
    student_id = student_response.json()["id"]
    
    course_response = client.post("/courses/", json={"course": sample_course, "role": "admin"})
    course_id = course_response.json()["id"]
    
    # Enroll student
    enrollment_data = {"user_id": student_id, "course_id": course_id}
    client.post("/enrollments/", json={"enrollment": enrollment_data, "role": "student"})
    
    # Try as student - should fail
    response = client.get(f"/enrollments/course/{course_id}?role=student")
    assert response.status_code == status.HTTP_403_FORBIDDEN
    
    # Try as admin - should succeed
    response = client.get(f"/enrollments/course/{course_id}?role=admin")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data) == 1
    assert data[0]["course_id"] == course_id

def test_get_course_enrollments_course_not_found(client):
    """Test retrieving enrollments for a non-existent course"""
    response = client.get("/enrollments/course/999?role=admin")
    assert response.status_code == status.HTTP_404_NOT_FOUND

def test_force_deregister_admin_only(client, sample_student, sample_course):
    """Test that only admins can force deregister"""
    # Create student and course
    student_response = client.post("/users/", json=sample_student)
    student_id = student_response.json()["id"]
    
    course_response = client.post("/courses/", json={"course": sample_course, "role": "admin"})
    course_id = course_response.json()["id"]
    
    # Enroll student
    enrollment_data = {"user_id": student_id, "course_id": course_id}
    enroll_response = client.post("/enrollments/", json={"enrollment": enrollment_data, "role": "student"})
    enrollment_id = enroll_response.json()["id"]
    
    # Try as student - should fail
    response = client.request(
        "DELETE",
        f"/enrollments/admin/{enrollment_id}",
        json={"role": "student"}
    )
    assert response.status_code == status.HTTP_403_FORBIDDEN
    
    # Try as admin - should succeed
    response = client.request(
        "DELETE",
        f"/enrollments/admin/{enrollment_id}",
        json={"role": "admin"}
    )
    assert response.status_code == status.HTTP_204_NO_CONTENT

def test_force_deregister_enrollment_not_found(client):
    """Test force deregistering a non-existent enrollment"""
    response = client.request(
        "DELETE",
        "/enrollments/admin/999",
        json={"role": "admin"}
    )
    assert response.status_code == status.HTTP_404_NOT_FOUND
