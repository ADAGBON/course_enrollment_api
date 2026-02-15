# Project Requirements Checklist

## ✅ Entities (REQUIRED)

### 1. User Entity
- ✅ `id` - Present in UserResponse model
- ✅ `name` - Present in UserBase model
- ✅ `email` - Present in UserBase model (EmailStr type)
- ✅ `role` - Present in UserBase model (Literal["student", "admin"])

### 2. Course Entity
- ✅ `id` - Present in CourseResponse model
- ✅ `title` - Present in CourseBase model
- ✅ `code` - Present in CourseBase model

### 3. Enrollment Entity
- ✅ `id` - Present in EnrollmentResponse model
- ✅ `user_id` - Present in EnrollmentBase model
- ✅ `course_id` - Present in EnrollmentBase model

---

## ✅ User Management (REQUIRED)

### Endpoints
- ✅ Create a user - `POST /users/` (implemented in `app/routers/users.py`)
- ✅ Retrieve all users - `GET /users/` (implemented)
- ✅ Retrieve a user by ID - `GET /users/{user_id}` (implemented)

### Validation Rules
- ✅ `name` must not be empty - Validated with `Field(..., min_length=1)` in models.py
- ✅ `email` must be a valid email format - Validated with `EmailStr` type
- ✅ `role` must be either "student" or "admin" - Validated with `Literal["student", "admin"]`

### Tests
- ✅ `test_create_user` - Tests user creation
- ✅ `test_create_user_empty_name` - Tests name validation
- ✅ `test_create_user_invalid_email` - Tests email validation
- ✅ `test_create_user_invalid_role` - Tests role validation
- ✅ `test_get_all_users` - Tests retrieving all users
- ✅ `test_get_user_by_id` - Tests retrieving user by ID
- ✅ `test_get_user_by_id_not_found` - Tests 404 error

---

## ✅ Course Access (REQUIRED)

### Public Access Endpoints
- ✅ Retrieve all courses - `GET /courses/` (public, no role required)
- ✅ Retrieve a course by ID - `GET /courses/{course_id}` (public, no role required)

### Admin-Only Access Endpoints
- ✅ Create a course - `POST /courses/` (admin only, checked with `check_admin_role()`)
- ✅ Update a course - `PUT /courses/{course_id}` (admin only)
- ✅ Delete a course - `DELETE /courses/{course_id}` (admin only)

### Validation Rules
- ✅ `title` must not be empty - Validated with `Field(..., min_length=1)`
- ✅ `code` must not be empty - Validated with `Field(..., min_length=1)`
- ✅ `code` must be unique - Checked in `create_course()` and `update_course()` functions

### Tests
- ✅ `test_get_all_courses_public_access` - Tests public access
- ✅ `test_get_course_by_id_public_access` - Tests public access by ID
- ✅ `test_get_course_by_id_not_found` - Tests 404 error
- ✅ `test_create_course_admin_only` - Tests admin-only restriction
- ✅ `test_create_course_empty_title` - Tests title validation
- ✅ `test_create_course_empty_code` - Tests code validation
- ✅ `test_create_course_duplicate_code` - Tests code uniqueness
- ✅ `test_update_course_admin_only` - Tests admin-only restriction
- ✅ `test_update_course_not_found` - Tests 404 error
- ✅ `test_update_course_duplicate_code` - Tests code uniqueness on update
- ✅ `test_delete_course_admin_only` - Tests admin-only restriction
- ✅ `test_delete_course_not_found` - Tests 404 error
- ✅ `test_delete_course_removes_enrollments` - Tests cascade deletion

---

## ✅ Enrollment Management - Students (REQUIRED)

### Endpoints
- ✅ Enroll a student in a course - `POST /enrollments/` (student only)
- ✅ Deregister a student from a course - `DELETE /enrollments/{enrollment_id}` (student only)
- ✅ Retrieve enrollments for a specific student - `GET /enrollments/student/{user_id}`

### Rules
- ✅ Only users with role "student" can enroll - Checked with `check_student_role()`
- ✅ Only users with role "student" can deregister - Checked with `check_student_role()`
- ✅ A student cannot enroll in the same course more than once - Checked in `enroll_student()` function
- ✅ Enrollment must fail if the student does not exist - Returns 404 if user_id not found
- ✅ Enrollment must fail if the course does not exist - Returns 404 if course_id not found
- ✅ Deregistration must fail if the enrollment does not exist - Returns 404 if enrollment_id not found

### Tests
- ✅ `test_enroll_student_student_only` - Tests student-only restriction
- ✅ `test_enroll_student_not_found` - Tests enrollment with non-existent student
- ✅ `test_enroll_course_not_found` - Tests enrollment with non-existent course
- ✅ `test_enroll_duplicate` - Tests duplicate enrollment prevention
- ✅ `test_deregister_student_student_only` - Tests student-only restriction
- ✅ `test_deregister_enrollment_not_found` - Tests 404 error
- ✅ `test_get_student_enrollments` - Tests retrieving student enrollments
- ✅ `test_get_student_enrollments_not_found` - Tests 404 error

---

## ✅ Admin Enrollment Oversight (REQUIRED)

### Endpoints
- ✅ Retrieve all enrollments - `GET /enrollments/?role=admin` (admin only)
- ✅ Retrieve enrollments for a specific course - `GET /enrollments/course/{course_id}?role=admin` (admin only)
- ✅ Force deregister a student from a course - `DELETE /enrollments/admin/{enrollment_id}` (admin only)

### Tests
- ✅ `test_get_all_enrollments_admin_only` - Tests admin-only restriction
- ✅ `test_get_course_enrollments_admin_only` - Tests admin-only restriction
- ✅ `test_get_course_enrollments_course_not_found` - Tests 404 error
- ✅ `test_force_deregister_admin_only` - Tests admin-only restriction
- ✅ `test_force_deregister_enrollment_not_found` - Tests 404 error

---

## ✅ Technical Requirements (REQUIRED)

- ✅ Use an in-memory data store - Implemented in `app/database.py` using dictionaries
- ✅ Apply data validation to all input data - Using Pydantic models with Field validators
- ✅ Use appropriate HTTP status codes:
  - ✅ 201 Created - For successful creation
  - ✅ 200 OK - For successful retrieval/update
  - ✅ 204 No Content - For successful deletion
  - ✅ 400 Bad Request - For validation errors (duplicate code, already enrolled)
  - ✅ 403 Forbidden - For role-based access violations
  - ✅ 404 Not Found - For non-existent resources
  - ✅ 422 Unprocessable Entity - For Pydantic validation errors
- ✅ Organize code into multiple files and folders:
  - ✅ `app/` folder structure
  - ✅ `app/routers/` for endpoint organization
  - ✅ `app/models.py` for data models
  - ✅ `app/database.py` for data storage
  - ✅ `main.py` for application entry point
- ✅ Write API tests for all endpoints - Comprehensive test suite in `tests/` folder

---

## ✅ Testing Requirements (MANDATORY)

- ✅ Cover all endpoints:
  - ✅ User endpoints (create, get all, get by ID)
  - ✅ Course endpoints (get all, get by ID, create, update, delete)
  - ✅ Enrollment endpoints (enroll, deregister, get student enrollments, get all, get by course, force deregister)
- ✅ Test role-based behavior:
  - ✅ Student vs admin restrictions tested
  - ✅ Public access tested
  - ✅ Admin-only operations tested
  - ✅ Student-only operations tested

---

## ✅ Documentation (REQUIRED)

- ✅ README.md exists
- ✅ Explains how to run the API - Section "Running the API" with uvicorn command
- ✅ Explains how to run the tests - Section "Running the Tests" with pytest commands
- ✅ Project structure documented
- ✅ API endpoints documented
- ✅ Request examples provided
- ✅ Validation rules documented
- ✅ Role-based access control explained

---

## ✅ Additional Observations

### Code Quality
- ✅ Clean separation of concerns
- ✅ Proper error handling
- ✅ Type hints used
- ✅ Docstrings for functions
- ✅ Consistent code style

### Requirements.txt
- ✅ All necessary dependencies listed:
  - fastapi
  - uvicorn
  - pytest
  - httpx (for TestClient)
  - pydantic[email]
  - email-validator

### Test Configuration
- ✅ `conftest.py` with fixtures for:
  - Database reset (autouse=True)
  - Test client
  - Sample data (student, admin, course)

---

## ⚠️ Potential Issues to Verify

1. **Test Execution**: The tests should be run to ensure they all pass. The project structure and test coverage look comprehensive, but actual execution is needed to confirm.

2. **Edge Cases**: Most edge cases appear to be covered, but consider:
   - What happens when updating a course code to the same value? (Currently would fail, which might be correct)
   - Are there any race conditions in the in-memory store? (Not applicable for single-threaded FastAPI)

---

## Summary

**Status: ✅ ALL REQUIREMENTS APPEAR TO BE FULFILLED**

The project appears to meet all the specified requirements:
- All entities are properly defined
- All endpoints are implemented with correct access controls
- Validation rules are enforced
- Comprehensive test coverage
- Well-organized code structure
- Complete documentation

**Recommendation**: Run the test suite to confirm all tests pass before final submission.
