from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from ..core.database import get_db
from ..core.security import get_current_user, get_current_admin
from ..models.user import User
from ..models.server import Server
from ..schemas.server import ServerCreate, ServerUpdate, ServerResponse, ServerAction

router = APIRouter()

@router.get("/", response_model=List[ServerResponse])
async def get_servers(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all servers with pagination and filtering."""
    query = db.query(Server)
    
    if status:
        query = query.filter(Server.status == status)
    
    servers = query.offset(skip).limit(limit).all()
    return servers

@router.get("/{server_id}", response_model=ServerResponse)
async def get_server(
    server_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a specific server by ID."""
    server = db.query(Server).filter(Server.id == server_id).first()
    if not server:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Server not found"
        )
    return server
@router.post("/", response_model=ServerResponse)
async def create_server(server_in: ServerCreate, db: Session = Depends(get_db)):
 
    db_server = Server(**server_in.model_dump()) 
    print("SAVING TO DB:", server_data)
    
    db.add(db_server)
    db.commit()
    db.refresh(db_server)
    return db_server

@router.put("/{server_id}", response_model=ServerResponse)
async def update_server(
    server_id: int,
    server_data: ServerUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """Update a server (Admin only)."""
    server = db.query(Server).filter(Server.id == server_id).first()
    if not server:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Server not found"
        )
    
    update_data = server_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(server, key, value)
    
    db.commit()
    db.refresh(server)
    return server

@router.delete("/{server_id}")
async def delete_server(
    server_id: int, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # 1. Find the server
    server = db.query(Server).filter(Server.id == server_id).first()
    if not server:
        raise HTTPException(status_code=404, detail="Server not found")

    try:
        # 2. DELETE RELATED DATA FIRST (Cascade)
        # This prevents the 500 error caused by foreign key constraints
        from ..models import Metric, Alert
        db.query(Metric).filter(Metric.server_id == server_id).delete()
        db.query(Alert).filter(Alert.server_id == server_id).delete()
        
        # 3. Delete the server itself
        db.delete(server)
        db.commit()
        return {"message": "Server and all related data deleted successfully"}
    
    except Exception as e:
        db.rollback()
        print(f"DELETE ERROR: {str(e)}") # This shows the error in your terminal
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

@router.post("/{server_id}/action")
async def server_action(
    server_id: int,
    action: ServerAction,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Perform action on server (start/stop/restart)."""
    server = db.query(Server).filter(Server.id == server_id).first()
    if not server:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Server not found"
        )
    
    # In a real implementation, this would trigger the actual server action
    # Here we just update the status
    if action.action == "start":
        server.status = "running"
    elif action.action == "stop":
        server.status = "stopped"
    elif action.action == "restart":
        server.status = "running"
    
    db.commit()
    db.refresh(server)
    
    return {
        "message": f"Server {action.action} initiated",
        "server": server
    }