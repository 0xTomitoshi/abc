"""
Robot device simulator for IoT framework.
Simulates autonomous solar panel cleaning robots publishing telemetry to MQTT.
"""

import json
import time
import argparse
import paho.mqtt.client as mqtt
from sensors import RobotSensorArray


class RobotSimulator:
    """Simulates a solar panel cleaning robot with IoT capabilities."""
    
    def __init__(self, robot_id: str, broker_host: str = "localhost", 
                 broker_port: int = 1883, publish_interval: int = 5):
        """
        Initialize robot simulator.
        
        Args:
            robot_id: Unique identifier for the robot
            broker_host: MQTT broker hostname
            broker_port: MQTT broker port
            publish_interval: Time between telemetry updates (seconds)
        """
        self.robot_id = robot_id
        self.broker_host = broker_host
        self.broker_port = broker_port
        self.publish_interval = publish_interval
        
        # Initialize MQTT client
        self.client = mqtt.Client(client_id=f"robot_{robot_id}")
        self.client.on_connect = self.on_connect
        self.client.on_disconnect = self.on_disconnect
        
        # Initialize sensor array
        self.sensors = RobotSensorArray(robot_id)
        
        # MQTT topics
        self.telemetry_topic = f"robots/{robot_id}/telemetry"
        self.status_topic = f"robots/{robot_id}/status"
        
        self.is_running = False
    
    def on_connect(self, client, userdata, flags, rc):
        """Callback for successful MQTT connection."""
        if rc == 0:
            print(f"[Robot {self.robot_id}] Connected to MQTT broker at {self.broker_host}:{self.broker_port}")
            self.is_running = True
        else:
            print(f"[Robot {self.robot_id}] Connection failed with code {rc}")
    
    def on_disconnect(self, client, userdata, rc):
        """Callback for MQTT disconnection."""
        print(f"[Robot {self.robot_id}] Disconnected from MQTT broker")
        self.is_running = False
    
    def connect(self):
        """Connect to MQTT broker."""
        try:
            print(f"[Robot {self.robot_id}] Connecting to MQTT broker...")
            self.client.connect(self.broker_host, self.broker_port, keepalive=60)
            self.client.loop_start()
        except Exception as e:
            print(f"[Robot {self.robot_id}] Error connecting to broker: {e}")
            raise
    
    def disconnect(self):
        """Disconnect from MQTT broker."""
        self.is_running = False
        self.client.loop_stop()
        self.client.disconnect()
        print(f"[Robot {self.robot_id}] Disconnected successfully")
    
    def publish_telemetry(self):
        """Collect and publish telemetry data to MQTT."""
        telemetry = self.sensors.get_telemetry()
        
        # Publish to telemetry topic
        payload = json.dumps(telemetry)
        result = self.client.publish(self.telemetry_topic, payload, qos=1)
        
        if result.rc == mqtt.MQTT_ERR_SUCCESS:
            print(f"[Robot {self.robot_id}] Published: {telemetry['status']} | "
                  f"Battery: {telemetry['battery_level']}% | "
                  f"Temp: {telemetry['motor_temperature']}°C | "
                  f"Location: ({telemetry['latitude']}, {telemetry['longitude']})")
        else:
            print(f"[Robot {self.robot_id}] Publish failed with code {result.rc}")
        
        # Publish alert if error detected
        if telemetry['has_error']:
            alert = {
                "robot_id": self.robot_id,
                "timestamp": telemetry['timestamp'],
                "alert_type": "ERROR",
                "message": f"Robot status: {telemetry['status']}"
            }
            self.client.publish(self.status_topic, json.dumps(alert), qos=1)
            print(f"[Robot {self.robot_id}] ⚠️  ALERT: {alert['message']}")
    
    def run(self):
        """Main loop to continuously publish telemetry."""
        print(f"[Robot {self.robot_id}] Starting telemetry transmission...")
        print(f"[Robot {self.robot_id}] Publishing every {self.publish_interval} seconds")
        print(f"[Robot {self.robot_id}] Press Ctrl+C to stop\n")
        
        try:
            while self.is_running:
                self.publish_telemetry()
                time.sleep(self.publish_interval)
        except KeyboardInterrupt:
            print(f"\n[Robot {self.robot_id}] Shutting down...")
        finally:
            self.disconnect()


def main():
    """Main entry point for robot simulator."""
    parser = argparse.ArgumentParser(description="Solar Panel Cleaning Robot Simulator")
    parser.add_argument("--robot-id", type=str, default="ROBOT_001",
                       help="Unique robot identifier (default: ROBOT_001)")
    parser.add_argument("--broker", type=str, default="localhost",
                       help="MQTT broker hostname (default: localhost)")
    parser.add_argument("--port", type=int, default=1883,
                       help="MQTT broker port (default: 1883)")
    parser.add_argument("--interval", type=int, default=5,
                       help="Publish interval in seconds (default: 5)")
    
    args = parser.parse_args()
    
    # Create and run robot simulator
    robot = RobotSimulator(
        robot_id=args.robot_id,
        broker_host=args.broker,
        broker_port=args.port,
        publish_interval=args.interval
    )
    
    robot.connect()
    time.sleep(1)  # Give connection time to establish
    robot.run()


if __name__ == "__main__":
    main()
