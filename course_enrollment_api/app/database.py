from typing import Dict

# In-memory data stores
users_db: Dict[int, dict] = {}
courses_db: Dict[int, dict] = {}
enrollments_db: Dict[int, dict] = {}

# ID counters
user_id_counter = 1
course_id_counter = 1
enrollment_id_counter = 1

def get_next_user_id() -> int:
    global user_id_counter
    current_id = user_id_counter
    user_id_counter += 1
    return current_id

def get_next_course_id() -> int:
    global course_id_counter
    current_id = course_id_counter
    course_id_counter += 1
    return current_id

def get_next_enrollment_id() -> int:
    global enrollment_id_counter
    current_id = enrollment_id_counter
    enrollment_id_counter += 1
    return current_id

def reset_database():
    """Reset all databases (useful for testing)"""
    global users_db, courses_db, enrollments_db
    global user_id_counter, course_id_counter, enrollment_id_counter
    users_db.clear()
    courses_db.clear()
    enrollments_db.clear()
    user_id_counter = 1
    course_id_counter = 1
    enrollment_id_counter = 1
