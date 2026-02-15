from fastapi import APIRouter, HTTPException, status
from typing import List
from app.models import UserCreate, UserResponse
from app import database

router = APIRouter()

@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(user: UserCreate):
    """Create a new user"""
    user_id = database.get_next_user_id()
    user_dict = {
        "id": user_id,
        "name": user.name,
        "email": user.email,
        "role": user.role
    }
    database.users_db[user_id] = user_dict
    return UserResponse(**user_dict)

@router.get("/", response_model=List[UserResponse])
async def get_all_users():
    """Retrieve all users"""
    return [UserResponse(**user) for user in database.users_db.values()]

@router.get("/{user_id}", response_model=UserResponse)
async def get_user_by_id(user_id: int):
    """Retrieve a user by ID"""
    if user_id not in database.users_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return UserResponse(**database.users_db[user_id])
