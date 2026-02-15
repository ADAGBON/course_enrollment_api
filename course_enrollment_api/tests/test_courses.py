import pytest
from fastapi import status

def test_get_all_courses_public_access(client, sample_course):
    """Test that anyone can retrieve all courses"""
    # Create course as admin
    client.post("/courses/", json={"course": sample_course, "role": "admin"})
    
    # Public access - no role required
    response = client.get("/courses/")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data) == 1
    assert data[0]["title"] == sample_course["title"]

def test_get_course_by_id_public_access(client, sample_course):
    """Test that anyone can retrieve a course by ID"""
    # Create course as admin
    client.post("/courses/", json={"course": sample_course, "role": "admin"})
    
    # Get all courses to find the ID
    courses = client.get("/courses/").json()
    course_id = courses[0]["id"]
    
    # Public access
    response = client.get(f"/courses/{course_id}")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["title"] == sample_course["title"]

def test_get_course_by_id_not_found(client):
    """Test retrieving a non-existent course"""
    response = client.get("/courses/999")
    assert response.status_code == status.HTTP_404_NOT_FOUND

def test_create_course_admin_only(client, sample_course):
    """Test that only admins can create courses"""
    # Try as student - should fail
    response = client.post("/courses/", json={"course": sample_course, "role": "student"})
    assert response.status_code == status.HTTP_403_FORBIDDEN
    
    # Try as admin - should succeed
    response = client.post("/courses/", json={"course": sample_course, "role": "admin"})
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["title"] == sample_course["title"]
    assert data["code"] == sample_course["code"]
    assert "id" in data

def test_create_course_empty_title(client):
    """Test creating a course with empty title"""
    course = {"title": "", "code": "CS101"}
    response = client.post("/courses/", json={"course": course, "role": "admin"})
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

def test_create_course_empty_code(client):
    """Test creating a course with empty code"""
    course = {"title": "Test Course", "code": ""}
    response = client.post("/courses/", json={"course": course, "role": "admin"})
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

def test_create_course_duplicate_code(client, sample_course):
    """Test that course code must be unique"""
    # Create first course
    client.post("/courses/", json={"course": sample_course, "role": "admin"})
    
    # Try to create another course with same code
    response = client.post("/courses/", json={"course": sample_course, "role": "admin"})
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "unique" in response.json()["detail"].lower()

def test_update_course_admin_only(client, sample_course):
    """Test that only admins can update courses"""
    # Create course
    create_response = client.post("/courses/", json={"course": sample_course, "role": "admin"})
    course_id = create_response.json()["id"]
    
    # Try as student - should fail
    update_data = {"title": "Updated Title", "code": None}
    response = client.put(f"/courses/{course_id}", json={"course_update": update_data, "role": "student"})
    assert response.status_code == status.HTTP_403_FORBIDDEN
    
    # Try as admin - should succeed
    response = client.put(f"/courses/{course_id}", json={"course_update": update_data, "role": "admin"})
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["title"] == "Updated Title"

def test_update_course_not_found(client):
    """Test updating a non-existent course"""
    update_data = {"title": "Updated Title", "code": None}
    response = client.put("/courses/999", json={"course_update": update_data, "role": "admin"})
    assert response.status_code == status.HTTP_404_NOT_FOUND

def test_update_course_duplicate_code(client, sample_course):
    """Test that updated course code must be unique"""
    # Create two courses
    course1 = {"title": "Course 1", "code": "CS101"}
    course2 = {"title": "Course 2", "code": "CS102"}
    create1 = client.post("/courses/", json={"course": course1, "role": "admin"})
    create2 = client.post("/courses/", json={"course": course2, "role": "admin"})
    course1_id = create1.json()["id"]
    
    # Try to update course2 with course1's code
    update_data = {"title": None, "code": "CS101"}
    response = client.put(f"/courses/{create2.json()['id']}", json={"course_update": update_data, "role": "admin"})
    assert response.status_code == status.HTTP_400_BAD_REQUEST

def test_delete_course_admin_only(client, sample_course):
    """Test that only admins can delete courses"""
    # Create course
    create_response = client.post("/courses/", json={"course": sample_course, "role": "admin"})
    course_id = create_response.json()["id"]
    
    # Try as student - should fail
    response = client.request(
        "DELETE",
        f"/courses/{course_id}",
        json={"role": "student"}
    )
    assert response.status_code == status.HTTP_403_FORBIDDEN
    
    # Try as admin - should succeed
    response = client.request(
        "DELETE",
        f"/courses/{course_id}",
        json={"role": "admin"}
    )
    assert response.status_code == status.HTTP_204_NO_CONTENT
    
    # Verify course is deleted
    response = client.get(f"/courses/{course_id}")
    assert response.status_code == status.HTTP_404_NOT_FOUND

def test_delete_course_not_found(client):
    """Test deleting a non-existent course"""
    response = client.request(
        "DELETE",
        "/courses/999",
        json={"role": "admin"}
    )
    assert response.status_code == status.HTTP_404_NOT_FOUND

def test_delete_course_removes_enrollments(client, sample_student, sample_course):
    """Test that deleting a course removes all enrollments"""
    # Create student and course
    student_response = client.post("/users/", json=sample_student)
    student_id = student_response.json()["id"]
    
    course_response = client.post("/courses/", json={"course": sample_course, "role": "admin"})
    course_id = course_response.json()["id"]
    
    # Enroll student
    enrollment_data = {"user_id": student_id, "course_id": course_id}
    enroll_response = client.post("/enrollments/", json={"enrollment": enrollment_data, "role": "student"})
    enrollment_id = enroll_response.json()["id"]
    
    # Delete course
    client.request(
        "DELETE",
        f"/courses/{course_id}",
        json={"role": "admin"}
    )
    
    # Verify enrollment is removed
    response = client.get("/enrollments/student/{}".format(student_id))
    assert len(response.json()) == 0
