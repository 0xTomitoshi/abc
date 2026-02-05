"""
Sensor simulation module for solar panel cleaning robots.
Generates realistic telemetry data for IoT testing.
"""

import random
import time
from datetime import datetime
from typing import Dict, Tuple


class GPSSensor:
    """Simulates GPS coordinates for robot tracking."""
    
    def __init__(self, base_lat: float = 25.2048, base_lon: float = 55.2708):
        """
        Initialize GPS sensor with base coordinates (default: Dubai Solar Park).
        
        Args:
            base_lat: Base latitude
            base_lon: Base longitude
        """
        self.base_lat = base_lat
        self.base_lon = base_lon
        self.current_lat = base_lat
        self.current_lon = base_lon
    
    def get_coordinates(self) -> Tuple[float, float]:
        """
        Simulate robot movement with small GPS variations.
        
        Returns:
            Tuple of (latitude, longitude)
        """
        # Small random movement (within ~100 meters)
        self.current_lat += random.uniform(-0.0005, 0.0005)
        self.current_lon += random.uniform(-0.0005, 0.0005)
        
        # Keep within reasonable bounds of base location
        self.current_lat = max(self.base_lat - 0.01, min(self.base_lat + 0.01, self.current_lat))
        self.current_lon = max(self.base_lon - 0.01, min(self.base_lon + 0.01, self.current_lon))
        
        return round(self.current_lat, 6), round(self.current_lon, 6)


class BatterySensor:
    """Simulates battery level monitoring."""
    
    def __init__(self, initial_level: float = 100.0):
        """
        Initialize battery sensor.
        
        Args:
            initial_level: Initial battery percentage (0-100)
        """
        self.level = initial_level
        self.drain_rate = random.uniform(0.1, 0.3)  # % per reading
    
    def get_level(self) -> float:
        """
        Get current battery level with gradual drain.
        
        Returns:
            Battery level percentage (0-100)
        """
        self.level = max(0.0, self.level - self.drain_rate)
        
        # Simulate recharge when battery is low
        if self.level < 20.0:
            self.level = random.uniform(80.0, 100.0)
            
        return round(self.level, 2)


class TemperatureSensor:
    """Simulates motor temperature monitoring."""
    
    def __init__(self, base_temp: float = 45.0):
        """
        Initialize temperature sensor.
        
        Args:
            base_temp: Base operating temperature in Celsius
        """
        self.base_temp = base_temp
    
    def get_temperature(self) -> float:
        """
        Get current motor temperature with variations.
        
        Returns:
            Temperature in Celsius
        """
        # Normal operating range with small variations
        temp = self.base_temp + random.uniform(-5, 15)
        return round(temp, 2)


class StatusSensor:
    """Simulates robot operational status."""
    
    STATUSES = ["Idle", "Cleaning", "Moving", "Charging"]
    ERROR_STATUSES = ["Error", "Fault"]
    
    def __init__(self):
        """Initialize status sensor."""
        self.current_status = "Idle"
        self.status_counter = 0
        self.panel_section = 1
    
    def get_status(self) -> Dict[str, any]:
        """
        Get current robot status and cleaning information.
        
        Returns:
            Dictionary with status, panel section, and error flag
        """
        self.status_counter += 1
        
        # Simulate status changes every few readings
        if self.status_counter % 5 == 0:
            # 5% chance of error
            if random.random() < 0.05:
                self.current_status = random.choice(self.ERROR_STATUSES)
            else:
                self.current_status = random.choice(self.STATUSES)
        
        # Update panel section during cleaning
        if self.current_status == "Cleaning":
            if random.random() < 0.3:  # 30% chance to move to next section
                self.panel_section = min(100, self.panel_section + 1)
        
        return {
            "status": self.current_status,
            "panel_section": self.panel_section,
            "has_error": self.current_status in self.ERROR_STATUSES
        }


class RobotSensorArray:
    """Aggregates all robot sensors."""
    
    def __init__(self, robot_id: str, base_lat: float = 25.2048, base_lon: float = 55.2708):
        """
        Initialize complete sensor array for a robot.
        
        Args:
            robot_id: Unique robot identifier
            base_lat: Base latitude for GPS
            base_lon: Base longitude for GPS
        """
        self.robot_id = robot_id
        self.gps = GPSSensor(base_lat, base_lon)
        self.battery = BatterySensor()
        self.temperature = TemperatureSensor()
        self.status = StatusSensor()
    
    def get_telemetry(self) -> Dict:
        """
        Get complete telemetry data from all sensors.
        
        Returns:
            Dictionary with all sensor readings
        """
        lat, lon = self.gps.get_coordinates()
        status_data = self.status.get_status()
        
        return {
            "robot_id": self.robot_id,
            "timestamp": datetime.utcnow().isoformat(),
            "latitude": lat,
            "longitude": lon,
            "battery_level": self.battery.get_level(),
            "motor_temperature": self.temperature.get_temperature(),
            "status": status_data["status"],
            "panel_section": status_data["panel_section"],
            "has_error": status_data["has_error"]
        }
