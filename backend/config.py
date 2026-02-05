"""
Configuration settings for the backend server.
"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings."""
    
    # Application
    app_name: str = "IoT Solar Robot Monitoring System"
    debug: bool = True
    
    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    
    # MQTT Broker
    mqtt_broker_host: str = "localhost"
    mqtt_broker_port: int = 1883
    
    # Database
    database_url: str = "sqlite:///./iot_solar_robots.db"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
