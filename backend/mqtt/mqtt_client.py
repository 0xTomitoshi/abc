"""
MQTT client for backend server.
Subscribes to robot telemetry and processes incoming data.
"""

import json
import paho.mqtt.client as mqtt
from typing import Callable
import threading


class MQTTClient:
    """MQTT client for receiving robot telemetry."""
    
    def __init__(self, broker_host: str = "localhost", broker_port: int = 1883,
                 on_message_callback: Callable = None):
        """
        Initialize MQTT client.
        
        Args:
            broker_host: MQTT broker hostname
            broker_port: MQTT broker port
            on_message_callback: Callback function for processing messages
        """
        self.broker_host = broker_host
        self.broker_port = broker_port
        self.on_message_callback = on_message_callback
        
        # Initialize MQTT client
        self.client = mqtt.Client(client_id="backend_server")
        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message
        self.client.on_disconnect = self.on_disconnect
        
        self.is_connected = False
        self.subscribed_topics = []
    
    def on_connect(self, client, userdata, flags, rc):
        """Callback for successful MQTT connection."""
        if rc == 0:
            print(f"[MQTT Backend] Connected to broker at {self.broker_host}:{self.broker_port}")
            self.is_connected = True
            
            # Subscribe to all robot telemetry
            self.subscribe("robots/+/telemetry")
            self.subscribe("robots/+/status")
        else:
            print(f"[MQTT Backend] Connection failed with code {rc}")
    
    def on_disconnect(self, client, userdata, rc):
        """Callback for MQTT disconnection."""
        self.is_connected = False
        if rc != 0:
            print(f"[MQTT Backend] Unexpected disconnection. Reconnecting...")
    
    def on_message(self, client, userdata, msg):
        """
        Callback for received messages.
        
        Args:
            client: MQTT client instance
            userdata: User data
            msg: MQTT message
        """
        try:
            # Decode payload
            payload = json.loads(msg.payload.decode())
            
            # Log received message
            robot_id = payload.get('robot_id', 'Unknown')
            print(f"[MQTT Backend] Received from {robot_id} on {msg.topic}")
            
            # Process message with callback if provided
            if self.on_message_callback:
                self.on_message_callback(msg.topic, payload)
                
        except json.JSONDecodeError as e:
            print(f"[MQTT Backend] Error decoding message: {e}")
        except Exception as e:
            print(f"[MQTT Backend] Error processing message: {e}")
    
    def connect(self):
        """Connect to MQTT broker."""
        try:
            print(f"[MQTT Backend] Connecting to MQTT broker at {self.broker_host}:{self.broker_port}...")
            self.client.connect(self.broker_host, self.broker_port, keepalive=60)
            
            # Start network loop in background thread
            self.client.loop_start()
            
        except Exception as e:
            print(f"[MQTT Backend] Error connecting to broker: {e}")
            raise
    
    def disconnect(self):
        """Disconnect from MQTT broker."""
        self.client.loop_stop()
        self.client.disconnect()
        self.is_connected = False
        print("[MQTT Backend] Disconnected from broker")
    
    def subscribe(self, topic: str, qos: int = 1):
        """
        Subscribe to a topic.
        
        Args:
            topic: MQTT topic to subscribe to
            qos: Quality of Service level (0, 1, or 2)
        """
        result, mid = self.client.subscribe(topic, qos)
        
        if result == mqtt.MQTT_ERR_SUCCESS:
            self.subscribed_topics.append(topic)
            print(f"[MQTT Backend] Subscribed to topic: {topic}")
        else:
            print(f"[MQTT Backend] Failed to subscribe to topic: {topic}")
    
    def publish(self, topic: str, payload: dict, qos: int = 1):
        """
        Publish a message to a topic.
        
        Args:
            topic: MQTT topic
            payload: Message payload (dict)
            qos: Quality of Service level
        """
        if not self.is_connected:
            print("[MQTT Backend] Not connected to broker")
            return
        
        message = json.dumps(payload)
        result = self.client.publish(topic, message, qos)
        
        if result.rc == mqtt.MQTT_ERR_SUCCESS:
            print(f"[MQTT Backend] Published to {topic}")
        else:
            print(f"[MQTT Backend] Failed to publish to {topic}")
