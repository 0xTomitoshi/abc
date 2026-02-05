# IoT-Driven Framework for Solar Robot Monitoring

Real-time asset tracking and remote monitoring system for autonomous solar panel cleaning robots using IoT technologies.

## 📋 System Overview

This framework enables:
- **Real-time asset tracking** via GPS telemetry
- **Remote monitoring** of robot operational status
- **MQTT-based communication** for lightweight IoT messaging
- **REST API** for data access and management
- **Automated alert system** for errors and warnings

## 🏗️ Architecture

The system consists of:
1. **Device Layer** - Robot simulators with sensor arrays
2. **Communication Layer** - MQTT protocol for telemetry
3. **Backend Server** - FastAPI application with MQTT client
4. **Database Layer** - SQLite for data persistence
5. **API Layer** - RESTful endpoints for data access

## 🛠️ Prerequisites

- Python 3.8+
- Mosquitto MQTT Broker (or any MQTT broker)

## 📦 Installation

### 1. Install Dependencies

```bash
cd iot_solar_robot_framework
pip install -r requirements.txtP
```

### 2. Install Mosquitto MQTT Broker

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install mosquitto mosquitto-clients
sudo systemctl start mosquitto
sudo systemctl enable mosquitto
```

**macOS:**
```bash
brew install mosquitto
brew services start mosquitto
```

**Windows:**
Download from [mosquitto.org](https://mosquitto.org/download/)

### 3. Verify MQTT Broker

```bash
# Check if Mosquitto is running
mosquitto -v

# Or check the service status
sudo systemctl status mosquitto
```

## 🚀 Usage

### Step 1: Start the Backend Server

```bash
cd backend
python main.py
```

The server will:
- Initialize the database
- Connect to the MQTT broker
- Start listening for telemetry
- Launch API on http://localhost:8000

**API Documentation:** http://localhost:8000/docs

### Step 2: Run Robot Simulators

Open a new terminal and start one or more robots:

```bash
cd device_simulator

# Start first robot
python robot_sim.py --robot-id ROBOT_001 --interval 5

# In another terminal, start second robot
python robot_sim.py --robot-id ROBOT_002 --interval 5

# Start third robot with custom settings
python robot_sim.py --robot-id ROBOT_003 --broker localhost --port 1883 --interval 3
```

**Command Line Arguments:**
- `--robot-id`: Unique identifier (default: ROBOT_001)
- `--broker`: MQTT broker host (default: localhost)
- `--port`: MQTT broker port (default: 1883)
- `--interval`: Publishing interval in seconds (default: 5)

### Step 3: Monitor System

You can monitor the system through:

**1. API Endpoints:**

```bash
# Get all robots
curl http://localhost:8000/api/v1/robots

# Get specific robot
curl http://localhost:8000/api/v1/robots/ROBOT_001

# Get latest telemetry
curl http://localhost:8000/api/v1/telemetry/ROBOT_001/latest

# Get all alerts
curl http://localhost:8000/api/v1/alerts

# Get dashboard summary
curl http://localhost:8000/api/v1/dashboard/summary

# Get robot locations
curl http://localhost:8000/api/v1/dashboard/robot-locations
```

**2. Interactive API Documentation:**

Visit http://localhost:8000/docs for Swagger UI where you can test all endpoints.

## 📊 Data Flow

```
Robot Simulator
    ↓ (generates telemetry)
Sensor Array
    ↓ (publishes to MQTT)
MQTT Broker (Mosquitto)
    ↓ (subscribes)
Backend MQTT Client
    ↓ (processes)
Data Processor
    ↓ (stores)
SQLite Database
    ↑ (queries)
REST API
    ↓ (consumes)
Dashboard / Client Applications
```

## 🔌 API Endpoints

### Robots
- `GET /api/v1/robots` - List all robots
- `GET /api/v1/robots/{robot_id}` - Get robot details
- `POST /api/v1/robots` - Register new robot
- `GET /api/v1/robots/{robot_id}/stats` - Get robot statistics

### Telemetry
- `GET /api/v1/telemetry` - Get telemetry data (with filters)
- `GET /api/v1/telemetry/{robot_id}/latest` - Latest telemetry
- `POST /api/v1/telemetry` - Add telemetry (manual)

### Alerts
- `GET /api/v1/alerts` - Get alerts (with filters)
- `POST /api/v1/alerts` - Create alert
- `PATCH /api/v1/alerts/{alert_id}/resolve` - Resolve alert

### Dashboard
- `GET /api/v1/dashboard/summary` - Summary statistics
- `GET /api/v1/dashboard/robot-locations` - All robot locations

### Health
- `GET /api/v1/health` - API health check

## 📁 Project Structure

```
iot_solar_robot_framework/
│
├── device_simulator/
│   ├── robot_sim.py          # Robot simulator with MQTT publisher
│   └── sensors.py             # Sensor array simulation
│
├── backend/
│   ├── main.py                # FastAPI application entry point
│   ├── config.py              # Configuration settings
│   │
│   ├── api/
│   │   └── routes.py          # REST API endpoints
│   │
│   ├── mqtt/
│   │   └── mqtt_client.py     # MQTT client for receiving telemetry
│   │
│   ├── models/
│   │   └── robot.py           # Pydantic models
│   │
│   ├── database/
│   │   ├── db.py              # Database connection
│   │   └── schemas.py         # SQLAlchemy models
│   │
│   └── services/
│       └── data_processor.py  # Data processing logic
│
├── requirements.txt           # Python dependencies
└── README.md                 # This file
```

## 🗄️ Database Schema

### Robots Table
- Stores robot registration and current status
- Fields: robot_id, name, model, last_seen, current_location, battery_level, etc.

### Telemetry Table
- Stores all telemetry readings
- Fields: robot_id, timestamp, latitude, longitude, battery, temperature, status, etc.

### Alerts Table
- Stores system alerts and errors
- Fields: robot_id, timestamp, alert_type, message, resolved

## 🔍 Monitoring Features

The system automatically monitors and alerts on:
- ⚠️ **Low Battery** (< 20%)
- 🌡️ **High Temperature** (> 70°C)
- ❌ **Error Status** (robot reports error/fault)
- 📍 **Location Tracking** (GPS coordinates)

## 🧪 Testing the System

### 1. Quick Test

```bash
# Terminal 1: Start backend
cd backend
python main.py

# Terminal 2: Start robot
cd device_simulator
python robot_sim.py --robot-id TEST_ROBOT

# Terminal 3: Query API
curl http://localhost:8000/api/v1/robots
curl http://localhost:8000/api/v1/telemetry/TEST_ROBOT/latest
```

### 2. Multi-Robot Test

Start 3-5 robots with different IDs to simulate a solar farm deployment.

### 3. MQTT Direct Test

```bash
# Subscribe to all robot topics
mosquitto_sub -t "robots/#" -v

# Publish test message
mosquitto_pub -t "robots/TEST/telemetry" -m '{"robot_id":"TEST","latitude":25.2,"longitude":55.3,"battery_level":85}'
```

## 🔧 Configuration

Edit `backend/config.py` to customize:
- API host and port
- MQTT broker settings
- Database URL
- Debug mode

Or create a `.env` file in the backend directory:

```env
API_HOST=0.0.0.0
API_PORT=8000
MQTT_BROKER_HOST=localhost
MQTT_BROKER_PORT=1883
DEBUG=True
```

## 🛡️ Security Considerations

For production deployment:
1. Enable MQTT authentication
2. Use TLS/SSL for MQTT
3. Restrict CORS origins
4. Use PostgreSQL instead of SQLite
5. Add API authentication
6. Implement rate limiting

## 📈 Scalability

To scale the system:
1. Replace SQLite with PostgreSQL
2. Use Redis for caching
3. Deploy multiple backend instances
4. Use MQTT broker clustering
5. Implement message queuing (RabbitMQ/Kafka)

## 🐛 Troubleshooting

**MQTT Connection Failed:**
```bash
# Check if Mosquitto is running
sudo systemctl status mosquitto

# Restart Mosquitto
sudo systemctl restart mosquitto

# Check logs
journalctl -u mosquitto -f
```

**Database Errors:**
```bash
# Delete and reinitialize database
rm backend/iot_solar_robots.db
# Restart backend - it will recreate the database
```

**Port Already in Use:**
```bash
# Find process using port 8000
lsof -i :8000

# Kill the process
kill -9 <PID>
```

## 📝 Example Telemetry Data

```json
{
  "robot_id": "ROBOT_001",
  "timestamp": "2026-01-31T10:30:45.123456",
  "latitude": 25.2048,
  "longitude": 55.2708,
  "battery_level": 85.5,
  "motor_temperature": 48.2,
  "status": "Cleaning",
  "panel_section": 23,
  "has_error": false
}
```

## 🎯 Next Steps

1. Implement the dashboard (Streamlit)
2. Add authentication and authorization
3. Implement data analytics and reporting
4. Add predictive maintenance features
5. Deploy to cloud (AWS/Azure/GCP)

## 📄 License

This project is for academic and educational purposes.

## 👥 Contributors

[Add your name and details]

---

**Built with:** Python • FastAPI • MQTT • SQLAlchemy • SQLite
