from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from ..core.database import get_db
from ..core.security import get_current_user, get_current_admin
from ..models.user import User
from ..models.database_instance import DatabaseInstance
from ..schemas.database import DatabaseCreate, DatabaseUpdate, DatabaseResponse

router = APIRouter()

@router.get("/", response_model=List[DatabaseResponse])
async def get_databases(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db_type: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all database instances."""
    query = db.query(DatabaseInstance)
    
    if db_type:
        query = query.filter(DatabaseInstance.db_type == db_type)
    
    databases = query.offset(skip).limit(limit).all()
    return databases

@router.get("/{db_id}", response_model=DatabaseResponse)
async def get_database(
    db_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a specific database instance."""
    database = db.query(DatabaseInstance).filter(DatabaseInstance.id == db_id).first()
    if not database:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Database instance not found"
        )
    return database

@router.post("/", response_model=DatabaseResponse)
async def create_database(
    db_data: DatabaseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """Create a new database instance (Admin only)."""
    new_db = DatabaseInstance(**db_data.model_dump())
    db.add(new_db)
    db.commit()
    db.refresh(new_db)
    return new_db

@router.put("/{db_id}", response_model=DatabaseResponse)
async def update_database(
    db_id: int,
    db_data: DatabaseUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """Update a database instance (Admin only)."""
    database = db.query(DatabaseInstance).filter(DatabaseInstance.id == db_id).first()
    if not database:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Database instance not found"
        )
    
    update_data = db_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(database, key, value)
    
    db.commit()
    db.refresh(database)
    return database

@router.delete("/{db_id}")
async def delete_database(
    db_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """Delete a database instance (Admin only)."""
    database = db.query(DatabaseInstance).filter(DatabaseInstance.id == db_id).first()
    if not database:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Database instance not found"
        )
    
    db.delete(database)
    db.commit()
    return {"message": "Database instance deleted successfully"}

@router.post("/{db_id}/maintenance")
async def run_maintenance(
    db_id: int,
    maintenance_type: str = Query(..., pattern="^(VACUUM|ANALYZE|REINDEX)$"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Run database maintenance (VACUUM, ANALYZE, REINDEX)."""
    database = db.query(DatabaseInstance).filter(DatabaseInstance.id == db_id).first()
    if not database:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Database instance not found"
        )
    
    # In a real implementation, this would execute the maintenance command
    return {
        "message": f"Maintenance {maintenance_type} initiated for {database.name}",
        "database": database.name,
        "maintenance_type": maintenance_type
    }