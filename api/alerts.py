from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta

from ..core.database import get_db
from ..core.security import get_current_user, get_current_admin
from ..models.user import User
from ..models.alert import Alert, AlertSeverity, AlertStatus
from ..schemas.alert import AlertCreate, AlertUpdate, AlertResponse, AlertStats, AlertRule

router = APIRouter()

@router.get("/", response_model=List[AlertResponse])
async def get_alerts(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    severity: Optional[AlertSeverity] = None,
    status: Optional[AlertStatus] = None,
    server_id: Optional[int] = None,
    hours: Optional[int] = Query(None, ge=1, le=168),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all alerts with filtering."""
    query = db.query(Alert)
    
    if severity:
        query = query.filter(Alert.severity == severity)
    if status:
        query = query.filter(Alert.status == status)
    if server_id:
        query = query.filter(Alert.server_id == server_id)
    if hours:
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        query = query.filter(Alert.created_at >= cutoff)
    
    alerts = query.order_by(Alert.created_at.desc()).offset(skip).limit(limit).all()
    return alerts

@router.get("/{alert_id}", response_model=AlertResponse)
async def get_alert(
    alert_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a specific alert by ID."""
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alert not found"
        )
    return alert

@router.post("/", response_model=AlertResponse)
async def create_alert(
    alert_data: AlertCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new alert."""
    new_alert = Alert(
        **alert_data.model_dump(),
        status=AlertStatus.NEW
    )
    db.add(new_alert)
    db.commit()
    db.refresh(new_alert)
    
    # TODO: Send notification
    return new_alert

@router.put("/{alert_id}", response_model=AlertResponse)
async def update_alert(
    alert_id: int,
    alert_data: AlertUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update an alert."""
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alert not found"
        )
    
    update_data = alert_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(alert, key, value)
    
    db.commit()
    db.refresh(alert)
    return alert

@router.post("/{alert_id}/acknowledge", response_model=AlertResponse)
async def acknowledge_alert(
    alert_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Acknowledge an alert."""
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alert not found"
        )
    
    alert.status = AlertStatus.ACKNOWLEDGED
    alert.acknowledged_by = current_user.username
    alert.acknowledged_at = datetime.utcnow()
    
    db.commit()
    db.refresh(alert)
    return alert

@router.post("/{alert_id}/resolve", response_model=AlertResponse)
async def resolve_alert(
    alert_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Resolve an alert."""
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alert not found"
        )
    
    alert.status = AlertStatus.RESOLVED
    alert.resolved_by = current_user.username
    alert.resolved_at = datetime.utcnow()
    
    db.commit()
    db.refresh(alert)
    return alert

@router.get("/stats/", response_model=AlertStats)
async def get_alert_stats(
    hours: int = Query(24, ge=1, le=168),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get alert statistics."""
    cutoff = datetime.utcnow() - timedelta(hours=hours)
    
    query = db.query(Alert).filter(Alert.created_at >= cutoff)
    
    total = query.count()
    critical = query.filter(Alert.severity == AlertSeverity.CRITICAL).count()
    warning = query.filter(Alert.severity == AlertSeverity.WARNING).count()
    info = query.filter(Alert.severity == AlertSeverity.INFO).count()
    new = query.filter(Alert.status == AlertStatus.NEW).count()
    acknowledged = query.filter(Alert.status == AlertStatus.ACKNOWLEDGED).count()
    resolved = query.filter(Alert.status == AlertStatus.RESOLVED).count()
    
    return AlertStats(
        total=total,
        critical=critical,
        warning=warning,
        info=info,
        new=new,
        acknowledged=acknowledged,
        resolved=resolved
    )

@router.post("/rules/")
async def create_alert_rule(
    rule: AlertRule,
    current_user: User = Depends(get_current_admin)
):
    """Create alert rule (Admin only)."""
    # TODO: Store rule in database
    return {"message": "Alert rule created", "rule": rule}

@router.get("/rules/")
async def get_alert_rules(
    current_user: User = Depends(get_current_user)
):
    """Get all alert rules."""
    # TODO: Retrieve rules from database
    return {"rules": []}