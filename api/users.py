from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from sqlalchemy import func
from ..core.database import get_db
from ..core.security import get_current_user, get_current_admin
from ..models.user import User, UserRole
from ..repositories.user_repository import UserRepository
from app.core.database import get_db
from app import models, schemas
from app.models.user import User 
from app.api.auth import  get_password_hash
from ..schemas.user import (
    UserCreate, UserUpdate, UserResponse, UserListResponse,
    UserStats, UserPasswordChange
    
)

router = APIRouter()

@router.get("/", response_model=UserListResponse)
async def get_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    search: Optional[str] = None,
    active_only: bool = False,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """Get all users (Admin only)."""
    repo = UserRepository(db)
    users = repo.get_all_users(skip=skip, limit=limit, active_only=active_only, search=search)
    total = repo.get_user_count(active_only=active_only)
    
    return {
        "users": users,
        "total": total,
        "skip": skip,
        "limit": limit
    }

@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """Get a specific user (Admin only)."""
    repo = UserRepository(db)
    user = repo.get_user_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user

@router.post("/", response_model=UserResponse)
async def create_user(
    user_data: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """Create a new user (Admin only)."""
    repo = UserRepository(db)
    try:
        user = repo.create_user(
            username=user_data.username,
            email=user_data.email,
            password=user_data.password,
            full_name=user_data.full_name,
            role=user_data.role
        )
        return user
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    user_data: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """Update a user (Admin only)."""
    repo = UserRepository(db)
    
    # Check if user exists
    existing_user = repo.get_user_by_id(user_id)
    if not existing_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    try:
        update_data = user_data.model_dump(exclude_unset=True)
        user = repo.update_user(user_id, update_data)
        return user
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.delete("/{user_id}")
async def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """Delete a user (Admin only)."""
    repo = UserRepository(db)
    
    # Cannot delete self
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete your own account"
        )
    
    user = repo.get_user_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    repo.delete_user(user_id)
    return {"message": "User deleted successfully"}

@router.post("/{user_id}/toggle-active")
async def toggle_user_active(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """Toggle user active status (Admin only)."""
    repo = UserRepository(db)
    
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot deactivate your own account"
        )
    
    user = repo.toggle_user_active(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return {
        "message": f"User {user.username} is now {'active' if user.is_active else 'inactive'}",
        "is_active": user.is_active
    }

# At the top of backend/app/api/users.py
from app.api.auth import get_password_hash # Make sure this import is correct

@router.post("/{user_id}/change-password")
async def change_password(
    user_id: int, 
    request: schemas.UserPasswordChange, 
    db: Session = Depends(get_db)
):
    # 1. Fetch user
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # 2. Hash the password using the function we just imported
    user.password_hash = get_password_hash(request.new_password)

    # 3. Save to PostgreSQL
    db.add(user)
    db.commit()
    db.refresh(user)

    return {"message": "Success! Database updated."}

@router.get("/stats/", response_model=UserStats)
async def get_user_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """Get user statistics (Admin only)."""
    repo = UserRepository(db)
    return repo.get_user_stats()

