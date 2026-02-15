from fastapi import APIRouter, HTTPException, status
from typing import List
from app.models import CourseCreate, CourseUpdate, CourseResponse, CourseCreateRequest, CourseUpdateRequest, CourseDeleteRequest
from app import database

router = APIRouter()

def check_admin_role(role: str):
    """Check if user has admin role"""
    if role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can perform this action"
        )

@router.get("/", response_model=List[CourseResponse])
async def get_all_courses():
    """Retrieve all courses (public access)"""
    return [CourseResponse(**course) for course in database.courses_db.values()]

@router.get("/{course_id}", response_model=CourseResponse)
async def get_course_by_id(course_id: int):
    """Retrieve a course by ID (public access)"""
    if course_id not in database.courses_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )
    return CourseResponse(**database.courses_db[course_id])

@router.post("/", response_model=CourseResponse, status_code=status.HTTP_201_CREATED)
async def create_course(request: CourseCreateRequest):
    """Create a new course (admin only)"""
    check_admin_role(request.role)
    
    # Check if course code already exists
    for existing_course in database.courses_db.values():
        if existing_course["code"] == request.course.code:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Course code must be unique"
            )
    
    course_id = database.get_next_course_id()
    course_dict = {
        "id": course_id,
        "title": request.course.title,
        "code": request.course.code
    }
    database.courses_db[course_id] = course_dict
    return CourseResponse(**course_dict)

@router.put("/{course_id}", response_model=CourseResponse)
async def update_course(course_id: int, request: CourseUpdateRequest):
    """Update a course (admin only)"""
    check_admin_role(request.role)
    
    if course_id not in database.courses_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )
    
    existing_course = database.courses_db[course_id]
    
    # Check code uniqueness if code is being updated
    if request.course_update.code is not None:
        for cid, course in database.courses_db.items():
            if cid != course_id and course["code"] == request.course_update.code:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Course code must be unique"
                )
        existing_course["code"] = request.course_update.code
    
    if request.course_update.title is not None:
        existing_course["title"] = request.course_update.title
    
    return CourseResponse(**existing_course)

@router.delete("/{course_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_course(course_id: int, request: CourseDeleteRequest):
    """Delete a course (admin only)"""
    check_admin_role(request.role)
    
    if course_id not in database.courses_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )
    
    # Remove all enrollments for this course
    enrollments_to_remove = [
        eid for eid, enrollment in database.enrollments_db.items()
        if enrollment["course_id"] == course_id
    ]
    for eid in enrollments_to_remove:
        del database.enrollments_db[eid]
    
    del database.courses_db[course_id]
