"""
FastAPI routes for IoT robot monitoring API.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import List, Optional
from datetime import datetime, timedelta

from database.db import get_db
from database.schemas import Robot, Telemetry, Alert
from models.robot import (
    RobotResponse, RobotCreate,
    TelemetryResponse, TelemetryCreate,
    AlertResponse, AlertCreate,
    RobotStats
)
from services.data_processor import DataProcessor

router = APIRouter()


# ========== Robot Endpoints ==========

@router.get("/robots", response_model=List[RobotResponse])
def get_all_robots(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Get list of all registered robots."""
    robots = db.query(Robot).offset(skip).limit(limit).all()
    return robots


@router.get("/robots/{robot_id}", response_model=RobotResponse)
def get_robot(robot_id: str, db: Session = Depends(get_db)):
    """Get details of a specific robot."""
    robot = db.query(Robot).filter(Robot.robot_id == robot_id).first()
    if not robot:
        raise HTTPException(status_code=404, detail="Robot not found")
    return robot


@router.post("/robots", response_model=RobotResponse)
def create_robot(robot: RobotCreate, db: Session = Depends(get_db)):
    """Register a new robot."""
    # Check if robot already exists
    existing = db.query(Robot).filter(Robot.robot_id == robot.robot_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Robot already registered")
    
    new_robot = Robot(
        robot_id=robot.robot_id,
        name=robot.name or f"Robot {robot.robot_id}",
        model=robot.model
    )
    
    db.add(new_robot)
    db.commit()
    db.refresh(new_robot)
    return new_robot


@router.get("/robots/{robot_id}/stats", response_model=RobotStats)
def get_robot_statistics(robot_id: str, db: Session = Depends(get_db)):
    """Get statistics for a specific robot."""
    stats = DataProcessor.get_robot_stats(db, robot_id)
    if not stats:
        raise HTTPException(status_code=404, detail="Robot not found")
    return stats


# ========== Telemetry Endpoints ==========

@router.get("/telemetry", response_model=List[TelemetryResponse])
def get_all_telemetry(
    robot_id: Optional[str] = None,
    limit: int = Query(100, ge=1, le=1000),
    hours: int = Query(24, ge=1),
    db: Session = Depends(get_db)
):
    """
    Get telemetry data.
    
    Args:
        robot_id: Filter by specific robot (optional)
        limit: Maximum number of records
        hours: Get data from last N hours
    """
    query = db.query(Telemetry)
    
    # Filter by robot if specified
    if robot_id:
        query = query.filter(Telemetry.robot_id == robot_id)
    
    # Filter by time
    time_threshold = datetime.utcnow() - timedelta(hours=hours)
    query = query.filter(Telemetry.timestamp >= time_threshold)
    
    # Order by most recent first
    telemetry = query.order_by(desc(Telemetry.timestamp)).limit(limit).all()
    return telemetry


@router.get("/telemetry/{robot_id}/latest", response_model=TelemetryResponse)
def get_latest_telemetry(robot_id: str, db: Session = Depends(get_db)):
    """Get the most recent telemetry for a specific robot."""
    telemetry = db.query(Telemetry).filter(
        Telemetry.robot_id == robot_id
    ).order_by(desc(Telemetry.timestamp)).first()
    
    if not telemetry:
        raise HTTPException(status_code=404, detail="No telemetry found for this robot")
    return telemetry


@router.post("/telemetry", response_model=TelemetryResponse)
def create_telemetry(telemetry: TelemetryCreate, db: Session = Depends(get_db)):
    """Manually add telemetry data (usually via MQTT, but available via API)."""
    telemetry_dict = telemetry.dict()
    result = DataProcessor.process_telemetry(db, telemetry_dict)
    return result


# ========== Alert Endpoints ==========

@router.get("/alerts", response_model=List[AlertResponse])
def get_alerts(
    robot_id: Optional[str] = None,
    alert_type: Optional[str] = None,
    resolved: Optional[bool] = None,
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """
    Get alerts with optional filters.
    
    Args:
        robot_id: Filter by robot
        alert_type: Filter by alert type (ERROR, WARNING, INFO)
        resolved: Filter by resolution status
        limit: Maximum number of records
    """
    query = db.query(Alert)
    
    if robot_id:
        query = query.filter(Alert.robot_id == robot_id)
    if alert_type:
        query = query.filter(Alert.alert_type == alert_type)
    if resolved is not None:
        query = query.filter(Alert.resolved == resolved)
    
    alerts = query.order_by(desc(Alert.timestamp)).limit(limit).all()
    return alerts


@router.post("/alerts", response_model=AlertResponse)
def create_alert(alert: AlertCreate, db: Session = Depends(get_db)):
    """Create a new alert."""
    new_alert = Alert(
        robot_id=alert.robot_id,
        alert_type=alert.alert_type,
        message=alert.message,
        timestamp=alert.timestamp or datetime.utcnow()
    )
    
    db.add(new_alert)
    db.commit()
    db.refresh(new_alert)
    return new_alert


@router.patch("/alerts/{alert_id}/resolve")
def resolve_alert(alert_id: int, db: Session = Depends(get_db)):
    """Mark an alert as resolved."""
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    alert.resolved = True
    db.commit()
    return {"message": "Alert resolved", "alert_id": alert_id}


# ========== Dashboard Data Endpoints ==========

@router.get("/dashboard/summary")
def get_dashboard_summary(db: Session = Depends(get_db)):
    """Get summary statistics for dashboard."""
    total_robots = db.query(Robot).count()
    active_robots = db.query(Robot).filter(Robot.is_active == True).count()
    total_alerts = db.query(Alert).filter(Alert.resolved == False).count()
    
    # Get robots with low battery
    low_battery_robots = db.query(Robot).filter(
        Robot.battery_level < 20,
        Robot.is_active == True
    ).count()
    
    return {
        "total_robots": total_robots,
        "active_robots": active_robots,
        "unresolved_alerts": total_alerts,
        "low_battery_count": low_battery_robots,
        "timestamp": datetime.utcnow()
    }


@router.get("/dashboard/robot-locations")
def get_robot_locations(db: Session = Depends(get_db)):
    """Get current locations of all active robots."""
    robots = db.query(Robot).filter(
        Robot.is_active == True,
        Robot.current_latitude.isnot(None)
    ).all()
    
    locations = []
    for robot in robots:
        locations.append({
            "robot_id": robot.robot_id,
            "name": robot.name,
            "latitude": robot.current_latitude,
            "longitude": robot.current_longitude,
            "status": robot.current_status,
            "battery_level": robot.battery_level,
            "last_seen": robot.last_seen
        })
    
    return locations


# ========== Health Check ==========

@router.get("/health")
def health_check():
    """API health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow(),
        "service": "IoT Solar Robot Monitoring API"
    }
