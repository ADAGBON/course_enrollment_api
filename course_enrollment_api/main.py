from fastapi import FastAPI
from app.routers import users, courses, enrollments

app = FastAPI(title="Course Enrollment Management API", version="1.0.0")

app.include_router(users.router, prefix="/users", tags=["Users"])
app.include_router(courses.router, prefix="/courses", tags=["Courses"])
app.include_router(enrollments.router, prefix="/enrollments", tags=["Enrollments"])

@app.get("/")
async def root():
    return {"message": "Course Enrollment Management API"}
