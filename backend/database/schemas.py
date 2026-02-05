"""
Database schema definitions for IoT solar robot framework.
"""

from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()


class Robot(Base):
    """Robot asset table."""
    __tablename__ = "robots"
    
    id = Column(Integer, primary_key=True, index=True)
    robot_id = Column(String(50), unique=True, nullable=False, index=True)
    name = Column(String(100))
    model = Column(String(50))
    registration_date = Column(DateTime, default=datetime.utcnow)
    last_seen = Column(DateTime, default=datetime.utcnow)
    current_latitude = Column(Float)
    current_longitude = Column(Float)
    current_status = Column(String(20))
    battery_level = Column(Float)
    is_active = Column(Boolean, default=True)
    
    def __repr__(self):
        return f"<Robot(robot_id='{self.robot_id}', status='{self.current_status}')>"


class Telemetry(Base):
    """Telemetry data table."""
    __tablename__ = "telemetry"
    
    id = Column(Integer, primary_key=True, index=True)
    robot_id = Column(String(50), nullable=False, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    battery_level = Column(Float)
    motor_temperature = Column(Float)
    status = Column(String(20))
    panel_section = Column(Integer)
    has_error = Column(Boolean, default=False)
    
    def __repr__(self):
        return f"<Telemetry(robot_id='{self.robot_id}', timestamp='{self.timestamp}')>"


class Alert(Base):
    """Alert and error log table."""
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    robot_id = Column(String(50), nullable=False, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    alert_type = Column(String(20))  # ERROR, WARNING, INFO
    message = Column(Text)
    resolved = Column(Boolean, default=False)
    
    def __repr__(self):
        return f"<Alert(robot_id='{self.robot_id}', type='{self.alert_type}')>"
