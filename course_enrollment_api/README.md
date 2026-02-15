# Course Enrollment Management API

A RESTful API built with FastAPI for managing course enrollments with role-based access control.

## Features

- **User Management**: Create and retrieve users (students and admins)
- **Course Management**: Public access to view courses, admin-only access to create/update/delete
- **Enrollment Management**: Students can enroll/deregister from courses
- **Admin Oversight**: Admins can view all enrollments and force deregister students
- **Data Validation**: Comprehensive validation for all inputs
- **In-Memory Storage**: Simple in-memory data storage (no database required)

## Project Structure

```
course_enrollment_api/
├── app/
│   ├── __init__.py
│   ├── models.py          # Pydantic models for request/response validation
│   ├── database.py        # In-memory data stores
│   └── routers/
│       ├── __init__.py
│       ├── users.py       # User management endpoints
│       ├── courses.py     # Course management endpoints
│       └── enrollments.py # Enrollment management endpoints
├── tests/
│   ├── __init__.py
│   ├── conftest.py        # Pytest fixtures
│   ├── test_users.py      # User endpoint tests
│   ├── test_courses.py    # Course endpoint tests
│   └── test_enrollments.py # Enrollment endpoint tests
├── main.py                # FastAPI application entry point
├── requirements.txt       # Python dependencies
└── README.md             # This file
```

## Installation

1. **Clone or navigate to the project directory:**
   ```bash
   cd course_enrollment_api
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment:**
   - On Windows:
     ```bash
     venv\Scripts\activate
     ```
   - On macOS/Linux:
     ```bash
     source venv/bin/activate
     ```

4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Running the API

Start the FastAPI server using uvicorn:

```bash
uvicorn main:app --reload
```

The API will be available at:
- **API Base URL**: http://localhost:8000
- **Interactive API Documentation**: http://localhost:8000/docs
- **Alternative API Documentation**: http://localhost:8000/redoc

## Running the Tests

Run all tests using pytest:

```bash
pytest
```

For more verbose output:

```bash
pytest -v
```

To see print statements and detailed output:

```bash
pytest -v -s
```

Run specific test files:

```bash
pytest tests/test_users.py
pytest tests/test_courses.py
pytest tests/test_enrollments.py
```

## API Endpoints

### User Management

- `POST /users/` - Create a new user
- `GET /users/` - Retrieve all users
- `GET /users/{user_id}` - Retrieve a user by ID

### Course Management

**Public Access:**
- `GET /courses/` - Retrieve all courses
- `GET /courses/{course_id}` - Retrieve a course by ID

**Admin Only:**
- `POST /courses/` - Create a new course (requires `role: "admin"` in request body)
- `PUT /courses/{course_id}` - Update a course (requires `role: "admin"` in request body)
- `DELETE /courses/{course_id}` - Delete a course (requires `role: "admin"` in request body)

### Enrollment Management

**Student Only:**
- `POST /enrollments/` - Enroll a student in a course (requires `role: "student"` in request body)
- `DELETE /enrollments/{enrollment_id}` - Deregister a student from a course (requires `role: "student"` in request body)
- `GET /enrollments/student/{user_id}` - Retrieve enrollments for a specific student

**Admin Only:**
- `GET /enrollments/?role=admin` - Retrieve all enrollments (requires `role: "admin"` as query parameter)
- `GET /enrollments/course/{course_id}?role=admin` - Retrieve enrollments for a specific course (requires `role: "admin"` as query parameter)
- `DELETE /enrollments/admin/{enrollment_id}` - Force deregister a student (requires `role: "admin"` in request body)

## Request Examples

### Create a User
```json
POST /users/
{
  "name": "John Doe",
  "email": "john@example.com",
  "role": "student"
}
```

### Create a Course (Admin Only)
```json
POST /courses/
{
  "course": {
    "title": "Introduction to Python",
    "code": "CS101"
  },
  "role": "admin"
}
```

### Enroll a Student
```json
POST /enrollments/
{
  "enrollment": {
    "user_id": 1,
    "course_id": 1
  },
  "role": "student"
}
```

## Validation Rules

### Users
- `name` must not be empty
- `email` must be a valid email format
- `role` must be either "student" or "admin"

### Courses
- `title` must not be empty
- `code` must not be empty and must be unique

### Enrollments
- A student cannot enroll in the same course more than once
- Enrollment fails if the student or course does not exist
- Deregistration fails if the enrollment does not exist

## Role-Based Access Control

- **Public Access**: Anyone can view courses
- **Student Role**: Can enroll/deregister themselves and view their own enrollments
- **Admin Role**: Can create/update/delete courses, view all enrollments, and force deregister students

## Testing Coverage

The test suite covers:
- All endpoints (create, read, update, delete operations)
- Role-based access control (student vs admin restrictions)
- Data validation (empty fields, invalid formats, duplicates)
- Error handling (404 Not Found, 403 Forbidden, 400 Bad Request)
- Entity relationships (enrollments, course deletion cascading)

## Notes

- Authentication is not implemented (as per requirements)
- Role is provided in request data (body or query parameters)
- Data is stored in-memory and will be lost when the server restarts
- All tests must pass before submission

## License

This project is created for educational purposes.
