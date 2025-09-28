# Traffic Backend: AI-Powered Traffic Signal Analytics API

## 📘 Project Overview

This project serves as the backend API for an AI-powered traffic signal simulation and analytics platform. Its primary purpose is to ingest real-time and simulated traffic data, process it, perform analytics, and expose various functionalities through a RESTful API and WebSocket connections. The system aims to provide insights into traffic flow, optimize signal timings, and evaluate the environmental impact of traffic management strategies.

**Main Features and Functionalities:**

*   **Data Ingestion**: Receives detailed traffic simulation data, including vehicle counts, queue lengths, wait times, and signal phase information.
*   **Real-time Analytics**: Calculates and provides live metrics such as average wait times, speeds, and environmental impact (CO2 and fuel savings).
*   **Historical Analytics**: Offers time-series data for trends, performance comparisons (e.g., baseline vs. AI-controlled scenarios), and emergency event reporting.
*   **Signal Control & Monitoring**: Provides endpoints for retrieving current signal timings, as well as manual and emergency override capabilities for traffic signals.
*   **Real-time Data Streaming**: Utilizes WebSockets to push live traffic updates and analytics to connected frontend clients.
*   **Database Integration**: Stores and retrieves data using SQLAlchemy with a PostgreSQL database (or similar relational database).
*   **Mock Data Fallback**: Can operate with mock data when a real database or Redis connection is unavailable, facilitating development and testing.

## 🏗️ Architecture Summary

The Traffic Backend is built as a modular and scalable application using the FastAPI framework.

**High-level Architecture:**

The system follows a typical microservice-oriented architecture, with the FastAPI application acting as the central hub.

1.  **Data Producers**: External traffic simulators or real-world sensors send data to the backend's ingestion endpoints.
2.  **FastAPI Application (`fastapi_main.py`)**:
    *   Receives incoming HTTP requests (data ingestion, analytics queries, control commands).
    *   Manages WebSocket connections for real-time data streaming.
    *   Orchestrates interactions with various services (analytics, database, Redis).
3.  **Analytics Service (`analytics_service.py`)**: Processes raw and ingested data to derive meaningful metrics and reports.
4.  **Database**: Stores all persistent data, including raw traffic data, calculated metrics, simulation configurations, and emergency events.
5.  **Redis**: Used as a message broker for real-time communication, particularly for WebSocket updates and potentially inter-service communication.
6.  **WebSocket Manager (`websocket_service.py`)**: Handles WebSocket client connections, subscriptions, and broadcasting of real-time data.

**Technologies Used:**

*   **Backend Framework**: Python 3.x, FastAPI
*   **Web Server**: Uvicorn (ASGI server)
*   **Database**: PostgreSQL (via SQLAlchemy ORM)
*   **ORM**: SQLAlchemy
*   **Data Validation**: Pydantic
*   **Real-time Messaging**: Redis
*   **Asynchronous Operations**: `asyncio`
*   **Dependency Management**: `pip` and `requirements.txt`
*   **Containerization**: Docker, Docker Compose

**Frameworks, Libraries, and Tools Involved:**

*   `fastapi`: Web framework for building APIs.
*   `uvicorn`: ASGI server to run FastAPI applications.
*   `sqlalchemy`: SQL toolkit and Object-Relational Mapper.
*   `pydantic`: Data validation and settings management using Python type hints.
*   `redis`: Python client for Redis.
*   `psycopg2-binary`: PostgreSQL adapter for Python.
*   `python-dotenv`: For managing environment variables.
*   `alembic`: Database migration tool.
*   `logging`: Standard Python logging for observability.
*   `asyncio`: For concurrent operations.

## 📁 Directory & File Structure

The project is organized into several directories and files, each with a specific responsibility.

    ```
    traffic_backend/
    ├── app/
    │   ├── __init__.py
    │   ├── models.py
    │   ├── ingestion.py
    │   ├── analytics.py
    │   ├── signal_control.py
    │   ├── websocket.py
    ├── config/
    │   ├── __init__.py
    │   ├── settings.py
    ├── db/
    │   ├── __init__.py
    │   ├── models.py
    │   ├── session.py
    ├── services/
    │   ├── __init__.py
    │   ├── analytics_service.py
    │   ├── signal_control_service.py
    │   ├── websocket_service.py
    ├── utils/
    │   ├── __init__.py
    │   ├── helpers.py
    ├── fastapi_main.py
    ├── start.py
    ├── start_backend.bat
    ├── requirements.txt
    ├── .env
    ├── .env.test
    ├── README.md
    ├── Detailed_README.MD
    ```
    



**Highlight Unused or Test-Only Files:**

Based on the audit, the following files appear to be primarily for testing, experimentation, or might be redundant/unused in a production setup:

*   `docker_compose.txt`
*   `quick_install.py`
*   `test_realtime_data.py`
*   `frontend_data_simulator.py`
*   `realistic_traffic_simulator.py`
*   `realtime_traffic_simulator.py`
*   `test_frontend_realtime.py`
*   `test_signal_timing.py`
*   `test_websocket_connection.py`
*   `run_full_test.py`
*   `verify_setup.py`
*   `install_dependencies.py`
*   `start_complete_system.py`
*   `start_ml_websocket_server.py`
*   `start_websocket_server.py`
*   `websocket_backend.py`
*   `websocket_backend_db.py`
*   `websocket_endpoints.py`
*   `websocket_integration.py` (while used, its name suggests it might be a wrapper around `websocket_service.py` and could be integrated more directly)
*   `enhanced_simulation_service.py`
*   `enhanced_websocket_service.py`
*   `metrics_calculator.py`
*   `realtime_status_handler.py`
*   `app/analytics.py` (likely superseded by `analytics_service.py`)
*   `app/main.py` (likely superseded by `fastapi_main.py`)
*   `app/models.py` (likely superseded by `models.py` at the root)
*   `data_ingestion.py` (likely superseded by `app/ingestion.py` or integrated into `fastapi_main.py`)
*   `sqlalchemy_models.py` (likely superseded by `models.py`)
*   `requirements_txt.txt` (likely a duplicate of `requirements.txt`)

## 🔄 Code Flow Explanation

### Entry Point
The main entry point for the FastAPI application is `fastapi_main.py`. It is typically started using Uvicorn:

```bash
python -m uvicorn fastapi_main:app --host 0.0.0.0 --port 8000 --reload
```

The `start.py` or `start_backend.bat` scripts might automate this process.

### How Requests are Handled
1.  **Request Reception**: Uvicorn receives incoming HTTP requests (GET, POST) and WebSocket connections.
2.  **Routing**: FastAPI's `@app.get()`, `@app.post()`, `@app.websocket()` decorators in `fastapi_main.py` map incoming requests to specific asynchronous handler functions.
3.  **Middleware**: `CORSMiddleware` handles Cross-Origin Resource Sharing, allowing frontend applications to interact with the backend.
4.  **Pydantic Validation**: For POST requests (e.g., `/api/v1/ingest/simulation`), Pydantic models (`IngestedTrafficData`, `SimulationIngestRequest`) automatically validate the incoming JSON payload, ensuring data integrity.
5.  **Dependency Injection**: Functions like `get_db` (from `database_config.py`) are used to inject database sessions into route handlers, promoting clean code and testability.
6.  **Business Logic**: Route handlers call appropriate service functions (e.g., `analytics_service.get_average_wait_times()`, `ingestion_service.ingest_simulation_data()`) to perform the requested operations.
7.  **Error Handling**: Custom exception handlers (`@app.exception_handler(404)`, `@app.exception_handler(500)`) provide consistent error responses.

### How Data Flows Through the System

#### 1. Data Ingestion (`/api/v1/ingest/simulation`)
*   A client (e.g., `test_realtime_data.py` or a simulator) sends a POST request with `IngestedTrafficData` to `/api/v1/ingest/simulation`.
*   `fastapi_main.py` receives the request, validates the data using Pydantic models.
*   If `USE_REAL_DB` is `True`, the data is passed to `ingestion_service.ingest_simulation_data()` (from `data_ingestion.py` or `app/ingestion.py`) which stores it in the database (e.g., `RawTrafficData`, `TrafficData`, `PerformanceMetric`).
*   If `WEBSOCKET_ENABLED` is `True`, the ingested data is enhanced and published to Redis via `redis_service.publish()`.
*   The `websocket_manager` (in `websocket_service.py`) listens to Redis channels and broadcasts the data to subscribed WebSocket clients.

#### 2. Analytics Queries (`/api/v1/analytics/*`, `/api/v1/dashboard/*`, `/api/v1/charts/*`)
*   A client sends a GET request to an analytics endpoint (e.g., `/api/v1/dashboard/live-metrics`).
*   `fastapi_main.py` receives the request and calls methods on the `analytics_service` instance (from `analytics_service.py`).
*   `analytics_service` queries the database (using SQLAlchemy models like `TrafficData`, `PerformanceMetric`, `EmergencyEvent`) to retrieve and aggregate data.
*   The aggregated results are returned as JSON responses to the client.
*   If `USE_REAL_DB` is `False`, mock data is generated and returned.

#### 3. Real-time Signal Timings (`/api/v1/signals/timings`)
*   A client requests current signal timings.
*   If `USE_REAL_DB` is `True`, `fastapi_main.py` queries the database (`signals`, `intersections`, `signal_states` tables) to fetch the latest signal states.
*   If `USE_REAL_DB` is `False`, mock signal timing data is generated.
*   The signal timing information is returned as a JSON response.

#### 4. Signal Control (`/api/v1/signals/manual-override`, `/api/v1/signals/emergency-override`, `/api/v1/signals/reset-ai`)
*   Clients send POST requests to these endpoints to change signal states.
*   `fastapi_main.py` updates an in-memory `signal_states` dictionary (for mock control) or interacts with a real traffic control system (if implemented).
*   Confirmation of the action is returned to the client.

## 🗄️ Database Schema

The database schema is defined using SQLAlchemy ORM models in `models.py`. The primary database is PostgreSQL.

### Core Models:

1.  **`TrafficData`**
    *   **Purpose**: Stores granular traffic flow metrics for individual intersections and simulation points.
    *   **Fields**: `id`, `simulation_id`, `intersection_id`, `timestamp`, `vehicle_count`, `avg_wait_time`, `avg_speed`, `throughput`, `queue_length`, `signal_state`, `created_at`.
    *   **Relationships**: Implicitly linked to `Simulation` and `Intersection` via `simulation_id` and `intersection_id`.

2.  **`EnvironmentalMetrics`**
    *   **Purpose**: Records environmental impact data, such as fuel consumption and CO2 emissions.
    *   **Fields**: `id`, `simulation_id`, `intersection_id`, `timestamp`, `fuel_consumption`, `co2_emissions`, `fuel_saved`, `co2_saved`, `created_at`.
    *   **Relationships**: Implicitly linked to `Simulation` and `Intersection`.

3.  **`EmergencyEvents`**
    *   **Purpose**: Logs details of emergency vehicle events and their handling.
    *   **Fields**: `id`, `simulation_id`, `intersection_id`, `event_type`, `timestamp`, `response_time`, `priority_given`, `resolved_at`, `created_at`.
    *   **Relationships**: Implicitly linked to `Simulation` and `Intersection`.

4.  **`CalculatedMetrics`**
    *   **Purpose**: Stores various aggregated or derived metrics, often used for analytics and reporting.
    *   **Fields**: `id`, `simulation_id`, `intersection_id`, `metric_type` (e.g., "co2_saved", "fuel_saved"), `value`, `timestamp`, `created_at`.
    *   **Relationships**: Implicitly linked to `Simulation` and `Intersection`.

5.  **`RawTrafficData`**
    *   **Purpose**: Stores the raw, unprocessed JSON payloads received from data ingestion endpoints.
    *   **Fields**: `id`, `simulation_id`, `intersection_id`, `timestamp`, `data` (JSON string), `processed` (boolean flag), `created_at`.
    *   **Relationships**: Implicitly linked to `Simulation` and `Intersection`.

*(Note: The `models.py` file provided does not explicitly define `Simulation`, `SignalState`, `Signal`, `Intersection`, or `PerformanceMetric` models, but these are referenced in `analytics_service.py` and `fastapi_main.py`. It's possible they are defined in another file like `app/models.py` or `sqlalchemy_models.py`, or are implicitly handled by the database manager. For a complete understanding, these would need to be located.)*

## 🔌 API Endpoints

All API endpoints are prefixed with `/api/v1`.

### Health & System Information

*   **GET `/health`**
    *   **Purpose**: Checks the health status of the backend and its dependencies (database, Redis).
    *   **Response**: `{"status": "healthy" | "degraded", "database": "connected" | "mock_data", "redis": "connected" | "not_configured", "timestamp": "...", "service": "traffic-analytics-api", "using_real_db": true|false}`
*   **GET `/system/info`**
    *   **Purpose**: Provides basic system information and connection statistics.
    *   **Response**: `{"database": {"status": "connected", "type": "mock"}, "service_info": {"name": "...", "version": "...", "uptime": "..."}}`

### Data Ingestion

*   **POST `/api/v1/ingest/simulation`**
    *   **Purpose**: Ingests a single detailed traffic simulation data point.
    *   **Request Body (JSON)**:
        ```json
        {
          "data": {
            "simulation_id": "SIM_001",
            "timestamp": "2023-10-27T10:00:00Z",
            "intersection_id": "INT_001",
            "current_phase": {
              "phase_id": 1,
              "active_directions": ["north", "south"],
              "status": "GREEN",
              "remaining_time": 30
            },
            "direction_metrics": {
              "north": {
                "vehicle_counts": {"car": 10, "bus": 2, "truck": 1, "bike": 5, "rickshaw": 0},
                "queue_length": 5,
                "vehicles_crossed": 20,
                "avg_wait_time": 15.5
              },
              "south": {
                "vehicle_counts": {"car": 8, "bus": 1, "truck": 0, "bike": 3, "rickshaw": 0},
                "queue_length": 3,
                "vehicles_crossed": 18,
                "avg_wait_time": 12.0
              }
              // ... other directions
            },
            "overall_metrics": {
              "total_vehicles_passed": 150,
              "avg_wait_time_all_sides": 20.1,
              "throughput": 0.85,
              "avg_speed": 35.2,
              "cycle_time": 120
            },
            "realtime_status": {
                "current_phase": {
                    "phase_id": 0,
                    "active_directions": ["north", "south"],
                    "remaining_time": 45
                },
                "directions": {
                    "north": {"signal_status": "GREEN", "remaining_time": 45},
                    "south": {"signal_status": "GREEN", "remaining_time": 45},
                    "east": {"signal_status": "RED", "remaining_time": 10},
                    "west": {"signal_status": "RED", "remaining_time": 10}
                }
            }
          }
        }
        ```
    *   **Response**: `{"message": "Data ingested successfully", "result": {...}, "websocket_published": true|false, "intersection_id": "..."}`

### Dashboard & Live Metrics

*   **GET `/api/v1/dashboard/live-metrics`**
    *   **Purpose**: Retrieves current live metrics for dashboard display (wait times, speeds, environmental impact).
    *   **Response**: `{"timestamp": "...", "wait_times": {...}, "speeds": {...}, "environmental_impact": {...}}`
*   **GET `/api/v1/dashboard/performance-comparison`**
    *   **Purpose**: Provides data for comparing performance (e.g., baseline vs. AI).
    *   **Response**: `{"comparison": {...}, "emergency_handling": {...}, "generated_at": "..."}`

### Analytics

*   **GET `/api/v1/analytics/time-series/{simulation_id}`**
    *   **Purpose**: Gets time-series data for charts.
    *   **Query Params**: `metric` (e.g., "wait_time"), `interval_minutes`.
*   **GET `/api/v1/analytics/wait-times`**
    *   **Purpose**: Retrieves average wait time analytics with optional filters.
    *   **Query Params**: `simulation_id`, `intersection_id`, `time_window_hours`.
*   **GET `/api/v1/analytics/speeds`**
    *   **Purpose**: Retrieves average speed analytics.
    *   **Query Params**: `simulation_id`, `intersection_id`.
*   **GET `/api/v1/analytics/environmental-impact`**
    *   **Purpose**: Gets fuel savings and CO2 reduction metrics.
    *   **Query Params**: `simulation_id`, `comparison_mode`.
*   **GET `/api/v1/analytics/comparison/baseline-vs-ai`**
    *   **Purpose**: Compares baseline vs. AI performance.
    *   **Query Params**: `metric`, `intersection_id`, `time_window_hours`.
*   **GET `/api/v1/analytics/emergency-report`**
    *   **Purpose**: Generates a report on emergency vehicle handling.
    *   **Query Params**: `simulation_id`, `time_window_hours`.

### Signal Control

*   **GET `/api/v1/signals/timings`**
    *   **Purpose**: Gets current signal timings and states for an intersection.
    *   **Query Params**: `intersection_id` (Optional, default "INT_001").
    *   **Response**: `{"intersection_id": "...", "signals": [...], "current_phase": {...}, "timestamp": "...", "ai_status": "active"}`
*   **POST `/api/v1/signals/manual-override`**
    *   **Purpose**: Manually overrides a signal's state.
    *   **Request Body**: `{"lane_id": "...", "signal_state": "RED"|"GREEN"|"YELLOW", "duration": 30}`
*   **POST `/api/v1/signals/emergency-override`**
    *   **Purpose**: Activates an emergency override for a specific lane.
    *   **Request Body**: `{"lane_id": "...", "duration": 60}`
*   **POST `/api/v1/signals/reset-ai`**
    *   **Purpose**: Resets signals to AI control.
    *   **Request Body**: `{"intersection_id": "..."}`

### Chart Data

*   **GET `/api/v1/charts/wait-time-trend`**
    *   **Purpose**: Gets wait time trend data formatted for line charts.
    *   **Query Params**: `simulation_ids` (List of strings), `hours`.
*   **GET `/api/v1/charts/performance-scatter`**
    *   **Purpose**: Gets performance data formatted for scatter plots.

### Administrative

*   **POST `/api/v1/admin/clear-cache`**
    *   **Purpose**: Clears internal caches.
*   **GET `/api/v1/admin/database/init`**
    *   **Purpose**: Initializes database tables (development only).

### WebSockets

*   **WebSocket Endpoint**: `/ws/{client_id}`
    *   **Purpose**: Provides real-time data streaming. Clients can subscribe to channels (e.g., `traffic:{simulation_id}:{intersection_id}`, `simulation:{simulation_id}`) to receive updates.
    *   **Client Actions**: `subscribe`, `unsubscribe`, `control` (for sending commands).

## ⚙️ Configuration & Environment

### Local Setup

1.  **Clone the repository**:
    ```bash
    git clone <repository_url>
    cd "Traffic Backend"
    ```
2.  **Create a virtual environment**:
    ```bash
    python -m venv venc
    .\venc\Scripts\activate  # On Windows
    source venc/bin/activate # On macOS/Linux
    ```
3.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
    *Note: If you encounter issues with `psycopg2-binary`, ensure you have PostgreSQL development headers installed on your system and its `bin` directory added to your PATH.*
4.  **Set up PostgreSQL database**:
    *   Ensure a PostgreSQL server is running.
    *   Create a database for the project.
    *   Update your environment variables with the database connection string.
5.  **Run database migrations (if applicable)**:
    ```bash
    alembic upgrade head
    ```
6.  **Start the backend**:
    ```bash
    uvicorn fastapi_main:app --host 0.0.0.0 --port 8000 --reload
    ```
    Or use the provided script:
    ```bash
    .\start_backend.bat # On Windows
    ```

### Required Environment Variables

The application relies on environment variables for sensitive information and configuration. It's recommended to use a `.env` file in the root of the `Traffic Backend` directory (though `python-dotenv` is not explicitly imported in `fastapi_main.py`, it's a common practice).

*   `DATABASE_URL`: Connection string for the PostgreSQL database (e.g., `postgresql://user:password@host:port/dbname`).
*   `REDIS_URL`: Connection string for the Redis server (e.g., `redis://localhost:6379/0`).
*   `CORS_ORIGINS`: Comma-separated list of allowed origins for CORS (e.g., `http://localhost:8080,http://localhost:5173`).

### Configuration Files

*   `alembic.ini`: Configuration file for Alembic, the database migration tool.
*   `database_config.py`: Contains functions (`get_db`, `get_db_context`) for managing database sessions and connections.

## 🧪 Testing & Debugging

### How to Run Tests
The project includes a `tests/` directory with unit and integration tests.

To run tests, navigate to the `Traffic Backend` directory and execute:

```bash
pytest
```

Individual test files can be run as well, e.g.:

```bash
pytest tests/test_api.py
```

### Known Issues or Bugs
*   **Missing Database/Redis Modules**: If `sqlalchemy` or `redis` are not installed, the backend will fall back to mock data and disable WebSocket features, as indicated by warnings in the console. Ensure `requirements.txt` is up-to-date and dependencies are installed.
*   **`psycopg2-binary` Build Issues**: On some systems, `psycopg2-binary` might fail to build if PostgreSQL development headers (`pg_config`) are not found. Refer to the installation instructions for a solution.

### Logs or Debug Tools Used
*   **Logging**: The application uses Python's standard `logging` module. Log messages (INFO, WARNING, ERROR) are printed to the console.
*   **FastAPI Docs**: The interactive API documentation is available at `/docs` (Swagger UI) and `/redoc` (ReDoc) when the server is running.

🚦 AI-Powered Traffic Signal Analytics and Real-Time Control System
This project is a high-performance backend system built to manage, analyze, and optimize traffic signals using AI-powered analytics. It provides real-time data streaming, sophisticated performance metrics, and immediate signal control capabilities via a modern API and WebSocket architecture.

🌟 Project Highlights and Key Features
The system is built on FastAPI (for the backend) and uses React (for the frontend dashboard) and PostgreSQL/Redis (for data and messaging).

Feature Area

Description

Technology Used

Data Core

Stores detailed traffic data, environmental metrics, and performance logs. Supports time-series analysis and fallbacks to mock data if the database is unavailable.

PostgreSQL (SQLAlchemy ORM), TimescaleDB

Real-Time Streaming

Pushes live traffic updates and signal status changes to the dashboard instantly, eliminating slow polling. Includes automatic fallback if the connection fails.

WebSocket and Redis Pub/Sub

Signal Control

Provides API endpoints for Manual, Emergency, and AI-controlled signal timing overrides for a 4-way intersection.

REST API Endpoints, WebSocket for overrides

Analytics

Calculates live metrics like Average Wait Time, Throughput, Vehicle Speeds, and Environmental Impact (CO2 and Fuel Savings).

Analytics Service (Python)

Responsive Timers

Ensures the dashboard shows accurate, real-time countdown timers for traffic lights that synchronize with the backend's phase changes.

useRealTimeTraffic hook (Frontend)

🏗️ System Architecture and Data Flow
The system uses a Hybrid Architecture combining robust REST API calls for static data/commands and a WebSocket-Redis layer for true real-time updates.

High-Level Components
React Frontend (Dashboard): Uses a hybrid hook to connect to the backend. It prioritizes WebSocket for data and automatically falls back to Polling (every 8 seconds, or 2 seconds for older configs) if the connection is lost.

FastAPI Backend: The central hub for all logic, routing, and database/Redis interactions.

Redis Server: Acts as a message broker using its Pub/Sub (Publish/Subscribe) feature to instantly send updates from the simulation to the WebSocket Manager.

Enhanced Simulation Service: Generates realistic traffic data, including dynamic update intervals (0.5-3 seconds based on traffic state), and publishes this data directly to Redis.

🔄 Data Flow: Real-time Updates
Simulation generates new traffic data (e.g., phase change, new vehicle counts).

Enhanced Simulation Service publishes this data to a specific Redis channel (e.g., intersection_updates:INT_001).

The WebSocket Manager in the FastAPI backend subscribes to this Redis channel.

The WebSocket Manager receives the message and broadcasts it to all connected React clients for that intersection.

The React Frontend receives the WebSocket message and instantly updates the UI (signals, timers, metrics).

📤 Data Flow: Manual Overrides (Control)
Frontend sends a control command (e.g., Manual Override) via the established WebSocket connection.

WebSocket Endpoint in the backend processes the command.

The backend publishes the override command to a different Redis channel (e.g., intersection_overrides:INT_001).

The Simulation Service receives this override and adjusts the traffic signal cycle instantly.

The updated state flows back through the Real-time Update cycle (steps 1-4 above).

⚙️ Setup and Quick Start Guide
Prerequisites
Python 3.11+

Node.js (for the frontend)

Docker (recommended for running Redis)

1. Start Redis Server (Message Broker)
We use Docker as the easiest way to start Redis.

# Start Redis server on port 6379
docker run -d --name redis-traffic -p 6379:6379 redis:latest

2. Start the Backend System (FastAPI + Simulation)
Start all necessary services, including the FastAPI application and the enhanced simulation that publishes data to Redis.

cd "D:\Projects\SIH Dashboard\Traffic Backend"
# This script starts the FastAPI backend with WebSocket support, 
# and potentially the enhanced simulation service in background processes.
python start_complete_system.py

(Alternatively, you can run the FastAPI app directly with uvicorn fastapi_main:app --host 0.0.0.0 --port 8000 --reload and run the simulation service in a separate terminal.)

3. Start the Frontend Dashboard (React)
cd "D:\Projects\SIH Dashboard\quantum-junction-gui-main"
npm install  # if needed
npm run dev

4. Access the Application
Dashboard: http://localhost:5173

Backend API Documentation (Swagger): http://localhost:8000/docs

🚦 Signal Control and API Endpoints
The core functionalities are exposed through the FastAPI backend via REST and WebSocket endpoints.

Real-Time Monitoring Endpoints
These are constantly polled or replaced by WebSocket streams:

Method

Endpoint

Description

GET

/health

Checks status of backend, database, and Redis.

GET

/api/v1/dashboard/live-metrics

Retrieves current Wait Times, Speeds, and Environmental Metrics.

GET

/api/v1/signals/timings

Gets the current phase, signal status (R/Y/G), and time remaining for all lanes.

WS

/api/ws/intersection/{id}

WebSocket stream for live traffic and signal updates.

Control Endpoints
These endpoints allow the dashboard to change the state of the traffic signals.

Method

Endpoint

Action

Request Body Example

POST

/api/v1/signals/manual-override

Forces a specific lane to a signal state for a set duration.

{"lane_id": "n-straight", "signal_state": "green", "duration": 30}

POST

/api/v1/signals/emergency-override

Activates priority for an emergency lane (e.g., North), turning all others Red.

{"lane_id": "n-straight", "duration": 60}

POST

/api/v1/signals/reset-ai

Returns the intersection control back to the AI-driven or default cycling system.

{"intersection_id": "INT_001"}

Traffic Signal Timing Cycle (Example)
The system manages a standard 4-phase cycle:

Phase 0 (45s): North & South Straight/Right are GREEN.
Phase 1 (40s): East & West Straight/Right are GREEN.
Phase 2 (20s): North Left Turn is GREEN.
Phase 3 (15s): East Left Turn is GREEN. (Total Cycle Time: 120 seconds)

The frontend uses the remaining time from the /api/v1/signals/timings endpoint to run live countdown timers, with visual cues (yellow/red pulsing) for urgent phase changes.

🧪 Testing and Verification
Quick Test Sequence
Verify the backend API is running: curl http://localhost:8000/health

Check the WebSocket Service Status: curl http://localhost:8000/api/ws/status

Open the frontend dashboard (http://localhost:5173).

Verify the WebSocket Connection indicator is green.

Verify the Countdown Timers decrease every second and are synchronized with the green/red signal lights.

Run the full realistic simulation in a separate terminal to test dynamic traffic changes:

python run_full_test.py

Key Success Indicators
Component

Expected Behavior

Real-Time Updates

Signals and metrics update every ∼2 seconds (or instantly via WebSocket). No polling delay is visible.

Signal Timers

Countdowns decrease smoothly. Colors change correctly (Green → Yellow/Red warning).

Manual Override

Clicking an override button instantly changes the signal light on the dashboard and in the simulation output.

Error Handling

If the PostgreSQL database or Redis server is shut down, the backend automatically falls back to showing mock data instead of crashing.

Emergency Scenario

The simulation randomly triggers an emergency event (approx. 2% chance), and the affected direction immediately gets a green light.

📚 Technical Details
Python Realtime Status Handler (realtime_status_handler.py)
This utility is essential for minimizing the data sent over the WebSocket.

It extracts only the minimal signal phase and timing data from the large, full traffic simulation JSON.

It calculates the time remaining until a RED signal turns GREEN for queued lanes.

It ensures the output structure (realtime_status block) is clean and consistent for the frontend to consume.

Database Fallback System
The system is highly resilient:

Database Available: Uses real traffic simulation data from PostgreSQL/TimescaleDB.

Database Unavailable: Automatically uses realistic mock data for analytics and display, ensuring the dashboard remains functional for demos and development.

Data Consistency: The mock data structure mimics the real data structure, ensuring zero disruption to the frontend components during fallback.

Environmental Variables (.env)
Key configuration variables:

# Database
DATABASE_URL=postgresql://user:password@host:port/dbname

# Redis Configuration for Pub/Sub
REDIS_URL=redis://localhost:6379/0

# WebSocket Configuration
WEBSOCKET_ENABLED=true
INTERSECTION_ID=INT_001
UPDATE_INTERVAL=1 # Used for dynamic simulation/fallback polling speed

💻 Project Structure: File-to-Feature Mapping (For Developers)
This section maps the most important files to the features they implement. A new developer should focus on the "Core Backend Files" first.

1. Core Backend Files (FastAPI Application)
File / Module

Responsibility

Associated Features

Easy Explanation for New Dev

fastapi_main.py

Main Entry Point & Routing

API Routes (/health, /api/v1/*), Startup/Shutdown hooks, Integration of all services (Database, Redis, WebSocket).

This is the heart of the API. It defines all the URLs and calls the correct service functions.

models.py

Database Schema Definition

Data Core (SQLAlchemy ORM Models) for TrafficData, EnvironmentalMetrics, EmergencyEvents, etc.

Defines what data is stored in PostgreSQL (the tables and their structure).

analytics_service.py

Business Logic & Metrics

Analytics, Live Metrics (/live-metrics), Performance Comparison, Environmental Impact Calculation.

Where all the data crunching happens to calculate things like wait times and CO 
2
​
  savings.

app/ingestion.py

Data Reception & Validation

Handles incoming POST /api/v1/ingest/simulation data, validates structure, and saves to the database.

The gatekeeper for all incoming simulation data. Ensures data is clean and stored correctly.

2. Real-Time & Control System Files (WebSocket/Redis)
This layer is responsible for the push-based communication and instant signal control.

File / Module

Responsibility

Associated Features

Easy Explanation for New Dev

websocket_service.py

WebSocket Manager

Manages client connections, subscribes to Redis, and broadcasts messages to connected clients.

Manages the live connection to the dashboard and sends real-time data pushes.

realtime_status_handler.py

Real-Time Data Preparation

CRITICAL: Extracts minimal signal status, calculates the countdown time until RED signals turn GREEN.

Takes the huge simulation data chunk and pulls out just the signal status and countdown, optimizing WebSocket performance.

enhanced_simulation_service.py

Simulation Interface

Generates mock traffic data (if db/simulator fails), applies manual/emergency overrides, and publishes new state to Redis.

The service that updates the traffic state based on time or control commands, then announces it to Redis.

websocket_endpoints.py

WebSocket Control Handling

Defines the /api/ws/intersection/{id} endpoint and handles client control messages (e.g., manual_override).

Handles all the commands coming from the dashboard via the live connection.

3. Frontend Integration (Key Concepts)
While these are frontend (React) files, their logic is crucial for integration.

File / Module

Responsibility

Associated Features

Integration Focus

useHybridTrafficData.ts

Hybrid Data Hook

Real-Time Streaming, Reliability.

This hook tries to use WebSocket first. If the connection drops, it automatically switches to REST Polling (the fallback). Handles data from both sources.

LaneControl.tsx

UI/Timer Display

Responsive Timers, Signal Timings Fix.

The component responsible for displaying the live, pulsing countdown timer and changing signal colors.

useRealTimeTraffic.ts

Signal Timing Fix

Responsive Timers, Data Fetching.

Specifically designed to fetch and map data from the /api/v1/signals/timings endpoint to run accurate timers.

4. Directory Structure Overview
The codebase is organized using a standard FastAPI structure to separate concerns.

traffic-analytics-api/
├── app/                     # (Ingestion, analytics logic, potentially older files)
├── config/                  # Configuration files (settings.py)
├── db/                      # Database session and configuration setup
├── services/                # Core business logic (analytics_service.py, signal_control_service.py)
├── utils/                   # Helper functions
├── fastapi_main.py          # PRIMARY: Main API entry point and routing.
├── realtime_status_handler.py # PRIMARY: Data formatting for real-time stream.
├── enhanced_simulation_service.py # PRIMARY: Simulation state and Redis publishing.
├── requirements.txt         # Project dependencies (FastAPI, Redis, SQLAlchemy)
├── .env                     # Environment variables (DB URL, Redis URL, Ports)
└── scripts/                 # Utility/Testing scripts (start_complete_system.py, run_full_test.py, init_db.py)
