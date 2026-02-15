from fastapi import APIRouter, HTTPException, status, Query
from typing import List, Literal
from app.models import EnrollmentCreate, EnrollmentResponse, EnrollmentCreateRequest, EnrollmentDeleteRequest
from app import database

router = APIRouter()

def check_student_role(role: str):
    """Check if user has student role"""
    if role != "student":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only students can perform this action"
        )

def check_admin_role(role: str):
    """Check if user has admin role"""
    if role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can perform this action"
        )

@router.post("/", response_model=EnrollmentResponse, status_code=status.HTTP_201_CREATED)
async def enroll_student(request: EnrollmentCreateRequest):
    """Enroll a student in a course (student only)"""
    check_student_role(request.role)
    
    # Check if user exists
    if request.enrollment.user_id not in database.users_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )
    
    # Check if course exists
    if request.enrollment.course_id not in database.courses_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )
    
    # Check if already enrolled
    for existing_enrollment in database.enrollments_db.values():
        if (existing_enrollment["user_id"] == request.enrollment.user_id and 
            existing_enrollment["course_id"] == request.enrollment.course_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Student is already enrolled in this course"
            )
    
    enrollment_id = database.get_next_enrollment_id()
    enrollment_dict = {
        "id": enrollment_id,
        "user_id": request.enrollment.user_id,
        "course_id": request.enrollment.course_id
    }
    database.enrollments_db[enrollment_id] = enrollment_dict
    return EnrollmentResponse(**enrollment_dict)

@router.delete("/{enrollment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def deregister_student(enrollment_id: int, request: EnrollmentDeleteRequest):
    """Deregister a student from a course (student only)"""
    check_student_role(request.role)
    
    if enrollment_id not in database.enrollments_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Enrollment not found"
        )
    
    del database.enrollments_db[enrollment_id]

@router.get("/student/{user_id}", response_model=List[EnrollmentResponse])
async def get_student_enrollments(user_id: int):
    """Retrieve enrollments for a specific student"""
    if user_id not in database.users_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )
    
    student_enrollments = [
        EnrollmentResponse(**enrollment)
        for enrollment in database.enrollments_db.values()
        if enrollment["user_id"] == user_id
    ]
    return student_enrollments

@router.get("/", response_model=List[EnrollmentResponse])
async def get_all_enrollments(role: Literal["student", "admin"] = Query(...)):
    """Retrieve all enrollments (admin only)"""
    check_admin_role(role)
    return [EnrollmentResponse(**enrollment) for enrollment in database.enrollments_db.values()]

@router.get("/course/{course_id}", response_model=List[EnrollmentResponse])
async def get_course_enrollments(course_id: int, role: Literal["student", "admin"] = Query(...)):
    """Retrieve enrollments for a specific course (admin only)"""
    check_admin_role(role)
    
    if course_id not in database.courses_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )
    
    course_enrollments = [
        EnrollmentResponse(**enrollment)
        for enrollment in database.enrollments_db.values()
        if enrollment["course_id"] == course_id
    ]
    return course_enrollments

@router.delete("/admin/{enrollment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def force_deregister_student(enrollment_id: int, request: EnrollmentDeleteRequest):
    """Force deregister a student from a course (admin only)"""
    check_admin_role(request.role)
    
    if enrollment_id not in database.enrollments_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Enrollment not found"
        )
    
    del database.enrollments_db[enrollment_id]
