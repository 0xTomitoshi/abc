"""
Data processing service for telemetry and alerts.
"""

from datetime import datetime
from sqlalchemy.orm import Session
from database.schemas import Robot, Telemetry, Alert
from typing import Dict, Optional


class DataProcessor:
    """Processes and stores incoming IoT data."""
    
    @staticmethod
    def process_telemetry(db: Session, telemetry_data: Dict) -> Telemetry:
        """
        Process and store telemetry data.
        
        Args:
            db: Database session
            telemetry_data: Dictionary containing telemetry information
            
        Returns:
            Telemetry record
        """
        # Create telemetry record
        telemetry = Telemetry(
            robot_id=telemetry_data['robot_id'],
            timestamp=datetime.fromisoformat(telemetry_data.get('timestamp', datetime.utcnow().isoformat())),
            latitude=telemetry_data['latitude'],
            longitude=telemetry_data['longitude'],
            battery_level=telemetry_data.get('battery_level'),
            motor_temperature=telemetry_data.get('motor_temperature'),
            status=telemetry_data.get('status', 'Unknown'),
            panel_section=telemetry_data.get('panel_section'),
            has_error=telemetry_data.get('has_error', False)
        )
        
        db.add(telemetry)
        
        # Update robot record
        DataProcessor.update_robot_status(db, telemetry_data)
        
        # Create alert if error detected
        if telemetry_data.get('has_error'):
            DataProcessor.create_alert(
                db,
                robot_id=telemetry_data['robot_id'],
                alert_type="ERROR",
                message=f"Robot reported error status: {telemetry_data.get('status')}"
            )
        
        # Check for low battery
        if telemetry_data.get('battery_level', 100) < 20:
            DataProcessor.create_alert(
                db,
                robot_id=telemetry_data['robot_id'],
                alert_type="WARNING",
                message=f"Low battery: {telemetry_data.get('battery_level')}%"
            )
        
        # Check for high temperature
        if telemetry_data.get('motor_temperature', 0) > 70:
            DataProcessor.create_alert(
                db,
                robot_id=telemetry_data['robot_id'],
                alert_type="WARNING",
                message=f"High motor temperature: {telemetry_data.get('motor_temperature')}°C"
            )
        
        db.commit()
        return telemetry
    
    @staticmethod
    def update_robot_status(db: Session, telemetry_data: Dict) -> Robot:
        """
        Update robot status based on latest telemetry.
        
        Args:
            db: Database session
            telemetry_data: Dictionary containing telemetry information
            
        Returns:
            Updated Robot record
        """
        robot = db.query(Robot).filter(Robot.robot_id == telemetry_data['robot_id']).first()
        
        if not robot:
            # Create new robot if doesn't exist
            robot = Robot(
                robot_id=telemetry_data['robot_id'],
                name=f"Robot {telemetry_data['robot_id']}",
                model="SolarBot-X1"
            )
            db.add(robot)
        
        # Update robot status
        robot.last_seen = datetime.utcnow()
        robot.current_latitude = telemetry_data['latitude']
        robot.current_longitude = telemetry_data['longitude']
        robot.current_status = telemetry_data.get('status', 'Unknown')
        robot.battery_level = telemetry_data.get('battery_level')
        
        return robot
    
    @staticmethod
    def create_alert(db: Session, robot_id: str, alert_type: str, message: str) -> Alert:
        """
        Create a new alert.
        
        Args:
            db: Database session
            robot_id: Robot identifier
            alert_type: Type of alert (ERROR, WARNING, INFO)
            message: Alert message
            
        Returns:
            Alert record
        """
        alert = Alert(
            robot_id=robot_id,
            alert_type=alert_type,
            message=message,
            timestamp=datetime.utcnow()
        )
        
        db.add(alert)
        return alert
    
    @staticmethod
    def get_robot_stats(db: Session, robot_id: str) -> Optional[Dict]:
        """
        Get statistics for a specific robot.
        
        Args:
            db: Database session
            robot_id: Robot identifier
            
        Returns:
            Dictionary with robot statistics
        """
        robot = db.query(Robot).filter(Robot.robot_id == robot_id).first()
        if not robot:
            return None
        
        telemetry_count = db.query(Telemetry).filter(Telemetry.robot_id == robot_id).count()
        total_alerts = db.query(Alert).filter(Alert.robot_id == robot_id).count()
        unresolved_alerts = db.query(Alert).filter(
            Alert.robot_id == robot_id,
            Alert.resolved == False
        ).count()
        
        # Calculate average battery level
        avg_battery_result = db.query(Telemetry).filter(
            Telemetry.robot_id == robot_id
        ).with_entities(Telemetry.battery_level).all()
        
        avg_battery = None
        if avg_battery_result:
            battery_levels = [b[0] for b in avg_battery_result if b[0] is not None]
            if battery_levels:
                avg_battery = round(sum(battery_levels) / len(battery_levels), 2)
        
        return {
            "robot_id": robot_id,
            "total_telemetry_records": telemetry_count,
            "total_alerts": total_alerts,
            "unresolved_alerts": unresolved_alerts,
            "average_battery": avg_battery,
            "last_location": {
                "latitude": robot.current_latitude,
                "longitude": robot.current_longitude
            } if robot.current_latitude else None,
            "last_seen": robot.last_seen
        }
