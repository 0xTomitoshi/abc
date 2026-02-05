"""
Main FastAPI application for IoT Solar Robot Monitoring System.
Integrates REST API with MQTT telemetry processing.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import uvicorn

from config import settings
from database.db import init_database, get_db_session
from mqtt.mqtt_client import MQTTClient
from services.data_processor import DataProcessor
from api.routes import router


# Global MQTT client
mqtt_client = None


def process_mqtt_message(topic: str, payload: dict):
    """
    Callback function to process MQTT messages.
    
    Args:
        topic: MQTT topic
        payload: Message payload
    """
    try:
        with get_db_session() as db:
            if "telemetry" in topic:
                # Process telemetry data
                DataProcessor.process_telemetry(db, payload)
                print(f"[Backend] Processed telemetry from {payload.get('robot_id')}")
            
            elif "status" in topic:
                # Process status/alert messages
                DataProcessor.create_alert(
                    db,
                    robot_id=payload.get('robot_id'),
                    alert_type=payload.get('alert_type', 'INFO'),
                    message=payload.get('message', 'Status update')
                )
                print(f"[Backend] Processed alert from {payload.get('robot_id')}")
    
    except Exception as e:
        print(f"[Backend] Error processing message: {e}")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan events for the application.
    Handles startup and shutdown operations.
    """
    # Startup
    print(f"Starting {settings.app_name}...")
    
    # Initialize database
    init_database()
    
    # Initialize and connect MQTT client
    global mqtt_client
    mqtt_client = MQTTClient(
        broker_host=settings.mqtt_broker_host,
        broker_port=settings.mqtt_broker_port,
        on_message_callback=process_mqtt_message
    )
    
    try:
        mqtt_client.connect()
        print("[Backend] MQTT client connected and listening for telemetry...")
    except Exception as e:
        print(f"[Backend] Warning: Could not connect to MQTT broker: {e}")
        print("[Backend] API will still work, but real-time telemetry processing is disabled")
    
    yield
    
    # Shutdown
    print(f"Shutting down {settings.app_name}...")
    if mqtt_client and mqtt_client.is_connected:
        mqtt_client.disconnect()


# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    description="IoT-driven framework for real-time asset tracking and remote monitoring of autonomous solar panel cleaning robots",
    version="1.0.0",
    lifespan=lifespan
)


# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Include API routes
app.include_router(router, prefix="/api/v1", tags=["IoT Monitoring"])


@app.get("/")
def root():
    """Root endpoint."""
    return {
        "message": "IoT Solar Robot Monitoring System API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/v1/health"
    }


def main():
    """Main entry point to run the server."""
    uvicorn.run(
        "main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug
    )


if __name__ == "__main__":
    main()
