from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Literal

class UserBase(BaseModel):
    name: str = Field(..., min_length=1, description="User name")
    email: EmailStr
    role: Literal["student", "admin"]

class UserCreate(UserBase):
    pass

class UserResponse(UserBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

class CourseBase(BaseModel):
    title: str = Field(..., min_length=1, description="Course title")
    code: str = Field(..., min_length=1, description="Course code")

class CourseCreate(CourseBase):
    pass

class CourseUpdate(BaseModel):
    title: str | None = Field(None, min_length=1)
    code: str | None = Field(None, min_length=1)

class CourseResponse(CourseBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

class EnrollmentBase(BaseModel):
    user_id: int
    course_id: int

class EnrollmentCreate(EnrollmentBase):
    pass

class EnrollmentResponse(EnrollmentBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

class RoleRequest(BaseModel):
    role: Literal["student", "admin"]

class CourseCreateRequest(BaseModel):
    course: CourseCreate
    role: Literal["student", "admin"]

class CourseUpdateRequest(BaseModel):
    course_update: CourseUpdate
    role: Literal["student", "admin"]

class CourseDeleteRequest(BaseModel):
    role: Literal["student", "admin"]

class EnrollmentCreateRequest(BaseModel):
    enrollment: EnrollmentCreate
    role: Literal["student", "admin"]

class EnrollmentDeleteRequest(BaseModel):
    role: Literal["student", "admin"]
