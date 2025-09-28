"""
SQLAlchemy models for traffic data
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Boolean
from sqlalchemy.sql import func
from database import Base
from datetime import datetime

class TrafficData(Base):
    __tablename__ = "traffic_data"

    id = Column(Integer, primary_key=True, index=True)
    simulation_id = Column(String(100), index=True)
    intersection_id = Column(String(100), index=True)
    timestamp = Column(DateTime, default=func.now())
    vehicle_count = Column(Integer)
    avg_wait_time = Column(Float)
    avg_speed = Column(Float)
    throughput = Column(Float)
    queue_length = Column(Float)
    signal_state = Column(String(20))
    created_at = Column(DateTime, default=func.now())

class EnvironmentalMetrics(Base):
    __tablename__ = "environmental_metrics"

    id = Column(Integer, primary_key=True, index=True)
    simulation_id = Column(String(100), index=True)
    intersection_id = Column(String(100), index=True)
    timestamp = Column(DateTime, default=func.now())
    fuel_consumption = Column(Float)  # liters
    co2_emissions = Column(Float)     # grams
    fuel_saved = Column(Float)        # liters saved vs baseline
    co2_saved = Column(Float)         # grams saved vs baseline
    created_at = Column(DateTime, default=func.now())

class EmergencyEvents(Base):
    __tablename__ = "emergency_events"

    id = Column(Integer, primary_key=True, index=True)
    simulation_id = Column(String(100), index=True)
    intersection_id = Column(String(100), index=True)
    event_type = Column(String(50))   # "ambulance", "fire_truck", "police"
    timestamp = Column(DateTime, default=func.now())
    response_time = Column(Float)     # seconds
    priority_given = Column(Boolean, default=False)
    resolved_at = Column(DateTime)
    created_at = Column(DateTime, default=func.now())

class CalculatedMetrics(Base):
    __tablename__ = "calculated_metrics"

    id = Column(Integer, primary_key=True, index=True)
    simulation_id = Column(String(100), index=True)
    metric_type = Column(String(50), index=True)  # "co2_saved", "fuel_saved", etc.
    value = Column(Float)
    timestamp = Column(DateTime, default=func.now())
    created_at = Column(DateTime, default=func.now())

class RawTrafficData(Base):
    __tablename__ = "raw_traffic_data"

    id = Column(Integer, primary_key=True, index=True)
    simulation_id = Column(String(100), index=True)
    intersection_id = Column(String(100), index=True)
    timestamp = Column(DateTime, default=func.now())
    data = Column(Text)  # JSON string of raw data
    processed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=func.now())

class Simulation(Base):
    __tablename__ = "simulations"

    id = Column(Integer, primary_key=True, index=True)
    simulation_id = Column(String(100), unique=True, index=True)
    intersection_id = Column(String(100), index=True)
    start_time = Column(DateTime, default=func.now())
    end_time = Column(DateTime, nullable=True)
    status = Column(String(20), default="running")  # "running", "completed", "failed"
    total_vehicles = Column(Integer, default=0)
    total_cycles = Column(Integer, default=0)
    avg_wait_time = Column(Float, default=0.0)
    avg_speed = Column(Float, default=0.0)
    fuel_saved = Column(Float, default=0.0)
    co2_saved = Column(Float, default=0.0)
    emergency_events = Column(Integer, default=0)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

class SignalState(Base):
    __tablename__ = "signal_states"

    id = Column(Integer, primary_key=True, index=True)
    simulation_id = Column(String(100), index=True)
    intersection_id = Column(String(100), index=True)
    direction = Column(String(20), index=True)  # "north", "south", "east", "west"
    signal_status = Column(String(10))  # "RED", "GREEN", "YELLOW"
    remaining_time = Column(Integer)
    phase_id = Column(Integer)
    timestamp = Column(DateTime, default=func.now())
    created_at = Column(DateTime, default=func.now())

class PerformanceMetric(Base):
    __tablename__ = "performance_metrics"

    id = Column(Integer, primary_key=True, index=True)
    simulation_id = Column(String(100), index=True)
    intersection_id = Column(String(100), index=True)
    metric_name = Column(String(50), index=True)  # "throughput", "wait_time", "fuel_efficiency", etc.
    metric_value = Column(Float)
    metric_unit = Column(String(20))  # "vehicles/hour", "seconds", "liters", etc.
    measurement_time = Column(DateTime, default=func.now())
    baseline_value = Column(Float, nullable=True)  # For comparison
    improvement_percentage = Column(Float, nullable=True)  # % improvement over baseline
    created_at = Column(DateTime, default=func.now())

class EmergencyEvent(Base):
    __tablename__ = "enhanced_emergency_events"

    id = Column(Integer, primary_key=True, index=True)
    simulation_id = Column(String(100), index=True)
    intersection_id = Column(String(100), index=True)
    event_id = Column(String(100), unique=True, index=True)
    event_type = Column(String(50))  # "ambulance", "fire_truck", "police", "accident"
    direction = Column(String(20))  # Direction of emergency vehicle
    priority_level = Column(Integer, default=1)  # 1=highest, 5=lowest
    detected_at = Column(DateTime, default=func.now())
    signal_override_applied = Column(Boolean, default=False)
    response_time = Column(Float, nullable=True)  # Time to clear path (seconds)
    resolved_at = Column(DateTime, nullable=True)
    impact_on_traffic = Column(String(20), default="medium")  # "low", "medium", "high"
    created_at = Column(DateTime, default=func.now())

class Signal(Base):
    __tablename__ = "signals"

    id = Column(Integer, primary_key=True, index=True)
    intersection_id = Column(String(100), index=True)
    signal_id = Column(String(100), unique=True, index=True)
    direction = Column(String(20), index=True)  # "north", "south", "east", "west"
    lane_type = Column(String(20))  # "straight", "left_turn", "right_turn"
    current_state = Column(String(10), default="RED")  # "RED", "GREEN", "YELLOW"
    default_green_time = Column(Integer, default=30)  # Default green phase duration
    default_red_time = Column(Integer, default=60)  # Default red phase duration
    yellow_time = Column(Integer, default=5)  # Yellow phase duration
    is_active = Column(Boolean, default=True)
    last_updated = Column(DateTime, default=func.now())
    created_at = Column(DateTime, default=func.now())

class Intersection(Base):
    __tablename__ = "intersections"

    id = Column(Integer, primary_key=True, index=True)
    intersection_id = Column(String(100), unique=True, index=True)
    name = Column(String(200))
    location_lat = Column(Float, nullable=True)
    location_lng = Column(Float, nullable=True)
    address = Column(String(500), nullable=True)
    intersection_type = Column(String(50), default="4-way")  # "4-way", "3-way", "roundabout"
    traffic_volume = Column(String(20), default="medium")  # "low", "medium", "high"
    has_pedestrian_crossing = Column(Boolean, default=True)
    has_emergency_preemption = Column(Boolean, default=True)
    ai_control_enabled = Column(Boolean, default=True)
    status = Column(String(20), default="active")  # "active", "maintenance", "offline"
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())