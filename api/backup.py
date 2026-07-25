from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta
import os
import shutil
from ..services.backup_service import backup_service
from ..core.database import get_db
from ..core.security import get_current_user, get_current_admin
from ..models.user import User
from ..models.backup import Backup, BackupStatus, BackupType
from ..models.database_instance import DatabaseInstance
from ..schemas.backup import BackupCreate, BackupUpdate, BackupResponse, BackupRestore, BackupSchedule

router = APIRouter()

@router.get("/", response_model=List[BackupResponse])
async def get_backups(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    database_id: Optional[int] = None,
    status: Optional[BackupStatus] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all backups with filtering."""
    query = db.query(Backup)
    
    if database_id:
        query = query.filter(Backup.database_id == database_id)
    if status:
        query = query.filter(Backup.status == status)
    
    backups = query.order_by(Backup.created_at.desc()).offset(skip).limit(limit).all()
    return backups

@router.get("/{backup_id}", response_model=BackupResponse)
async def get_backup(
    backup_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a specific backup by ID."""
    backup = db.query(Backup).filter(Backup.id == backup_id).first()
    if not backup:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Backup not found"
        )
    return backup

@router.post("/", response_model=BackupResponse)
async def create_backup(
    backup_data: BackupCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new backup."""
    # Check if database exists
    database = db.query(DatabaseInstance).filter(
        DatabaseInstance.id == backup_data.database_id
    ).first()
    if not database:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Database instance not found"
        )
    
    # Create backup record
    new_backup = Backup(
        database_id=backup_data.database_id,
        backup_type=backup_data.backup_type,
        storage_location=backup_data.storage_location or f"/backups/{database.name}/",
        backup_file=f"{database.name}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.dump",
        status=BackupStatus.PENDING
    )
    db.add(new_backup)
    db.commit()
    db.refresh(new_backup)
    
    # TODO: Trigger actual backup process
    # For demo, mark as completed
    new_backup.status = BackupStatus.COMPLETED
    new_backup.backup_size = 100.5  # MB
    new_backup.completed_at = datetime.utcnow()
    db.commit()
    db.refresh(new_backup)
    
    return new_backup

@router.put("/{backup_id}", response_model=BackupResponse)
async def update_backup(
    backup_id: int,
    backup_data: BackupUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """Update a backup (Admin only)."""
    backup = db.query(Backup).filter(Backup.id == backup_id).first()
    if not backup:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Backup not found"
        )
    
    update_data = backup_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(backup, key, value)
    
    db.commit()
    db.refresh(backup)
    return backup

@router.post("/{backup_id}/restore")
async def restore_backup(
    backup_id: int,
    restore_data: BackupRestore = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Restore a backup."""
    backup = db.query(Backup).filter(Backup.id == backup_id).first()
    if not backup:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Backup not found"
        )
    
    if backup.status != BackupStatus.COMPLETED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Backup is not ready for restore"
        )
    
    # Determine target database
    target_db_id = restore_data.target_database_id if restore_data else backup.database_id
    database = db.query(DatabaseInstance).filter(
        DatabaseInstance.id == target_db_id
    ).first()
    if not database:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Target database not found"
        )
    
    # TODO: Actual restore process
    backup.status = BackupStatus.RESTORED
    backup.restored_at = datetime.utcnow()
    backup.restored_by = current_user.username
    db.commit()
    
    return {
        "message": "Backup restore initiated",
        "backup_id": backup_id,
        "database": database.name,
        "restored_at": backup.restored_at
    }

@router.delete("/{backup_id}")
async def delete_backup(
    backup_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """Delete a backup (Admin only)."""
    backup = db.query(Backup).filter(Backup.id == backup_id).first()
    if not backup:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Backup not found"
        )
    
    # Delete physical backup file
    if backup.backup_file and os.path.exists(backup.backup_file):
        try:
            os.remove(backup.backup_file)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_ERROR,
                detail=f"Failed to delete backup file: {str(e)}"
            )
    
    db.delete(backup)
    db.commit()
    
    return {"message": "Backup deleted successfully"}

@router.post("/schedule/")
async def create_backup_schedule(
    schedule: BackupSchedule,
    current_user: User = Depends(get_current_admin)
):
    """Create a backup schedule (Admin only)."""
    # TODO: Store schedule in database
    return {
        "message": "Backup schedule created",
        "schedule": schedule
    }

@router.get("/schedule/")
async def get_backup_schedules(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all backup schedules."""
    # TODO: Retrieve schedules from database
    return {"schedules": []}

@router.post("/", response_model=BackupResponse)
async def create_backup(
    backup_data: BackupCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new backup using the backup service."""
    try:
        backup = await backup_service.create_backup(
            database_id=backup_data.database_id,
            backup_type=backup_data.backup_type,
            storage_location=backup_data.storage_location
        )
        return backup
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.post("/{backup_id}/restore")
async def restore_backup(
    backup_id: int,
    restore_data: BackupRestore = None,
    current_user: User = Depends(get_current_user)
):
    """Restore a backup using the backup service."""
    try:
        result = await backup_service.restore_backup(
            backup_id=backup_id,
            target_database_id=restore_data.target_database_id if restore_data else None,
            restore_options={"restored_by": current_user.username}
        )
        return result
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )