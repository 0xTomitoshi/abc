"""
Telemetry-specific Pydantic models.
This file can be used for additional telemetry-related models if needed.
For now, telemetry models are in models/robot.py
"""

# This file is intentionally minimal as telemetry models are in robot.py
# It's here to maintain the project structure as specified

from .robot import TelemetryBase, TelemetryCreate, TelemetryResponse

__all__ = ['TelemetryBase', 'TelemetryCreate', 'TelemetryResponse']
