"""
Pydantic models for API request/response validation.
"""

from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List


class RobotBase(BaseModel):
    """Base robot model."""
    robot_id: str
    name: Optional[str] = None
    model: Optional[str] = "SolarBot-X1"


class RobotCreate(RobotBase):
    """Model for creating a new robot."""
    pass


class RobotResponse(RobotBase):
    """Model for robot response."""
    id: int
    registration_date: datetime
    last_seen: datetime
    current_latitude: Optional[float] = None
    current_longitude: Optional[float] = None
    current_status: Optional[str] = None
    battery_level: Optional[float] = None
    is_active: bool = True
    
    class Config:
        from_attributes = True


class TelemetryBase(BaseModel):
    """Base telemetry model."""
    robot_id: str
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    battery_level: Optional[float] = Field(None, ge=0, le=100)
    motor_temperature: Optional[float] = None
    status: Optional[str] = "Idle"
    panel_section: Optional[int] = Field(None, ge=1)
    has_error: bool = False


class TelemetryCreate(TelemetryBase):
    """Model for creating telemetry record."""
    timestamp: Optional[datetime] = None


class TelemetryResponse(TelemetryBase):
    """Model for telemetry response."""
    id: int
    timestamp: datetime
    
    class Config:
        from_attributes = True


class AlertBase(BaseModel):
    """Base alert model."""
    robot_id: str
    alert_type: str = Field(..., pattern="^(ERROR|WARNING|INFO)$")
    message: str


class AlertCreate(AlertBase):
    """Model for creating an alert."""
    timestamp: Optional[datetime] = None


class AlertResponse(AlertBase):
    """Model for alert response."""
    id: int
    timestamp: datetime
    resolved: bool = False
    
    class Config:
        from_attributes = True


class RobotStats(BaseModel):
    """Model for robot statistics."""
    robot_id: str
    total_telemetry_records: int
    total_alerts: int
    unresolved_alerts: int
    average_battery: Optional[float] = None
    last_location: Optional[dict] = None
    last_seen: Optional[datetime] = None
