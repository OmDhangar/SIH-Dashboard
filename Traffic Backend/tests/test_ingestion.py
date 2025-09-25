import pytest
import json
from app.ingestion import SimulationDataModel, VehicleCountsModel, CurrentPhaseModel, DirectionMetricsModel, OverallMetricsModel

def test_simulation_data_model():
    """Test SimulationDataModel validation."""
    sample_data = {
        "simulation_id": "SIM_001",
        "timestamp": "2023-12-01T10:00:00Z",
        "intersection_id": "INT_001",
        "current_phase": {
            "phase_id": 0,
            "active_directions": ["north", "south"],
            "status": "GREEN",
            "remaining_time": 30
        },
        "direction_metrics": {
            "north": {
                "vehicle_counts": {
                    "car": 10,
                    "bus": 1,
                    "truck": 0,
                    "bike": 2,
                    "rickshaw": 0
                },
                "queue_length": 3,
                "vehicles_crossed": 5,
                "avg_wait_time": 15.2
            },
            "south": {
                "vehicle_counts": {
                    "car": 8,
                    "bus": 0,
                    "truck": 1,
                    "bike": 1,
                    "rickshaw": 0
                },
                "queue_length": 2,
                "vehicles_crossed": 3,
                "avg_wait_time": 12.5
            }
        },
        "overall_metrics": {
            "total_vehicles_passed": 20,
            "avg_wait_time_all_sides": 18.5,
            "throughput": 0.75,
            "avg_speed": 35.2,
            "cycle_time": 120
        }
    }
    
    # Should not raise validation error
    model = SimulationDataModel(**sample_data)
    assert model.simulation_id == "SIM_001"
    assert model.intersection_id == "INT_001"
    assert len(model.direction_metrics) == 2
    assert model.overall_metrics.total_vehicles_passed == 20

def test_vehicle_counts_model():
    """Test VehicleCountsModel validation."""
    data = {
        "car": 15,
        "bus": 2,
        "truck": 1,
        "bike": 5,
        "rickshaw": 3
    }
    
    model = VehicleCountsModel(**data)
    assert model.car == 15
    assert model.bus == 2
    assert model.bike == 5

def test_invalid_timestamp():
    """Test validation with invalid timestamp."""
    invalid_data = {
        "simulation_id": "SIM_001",
        "timestamp": "invalid-timestamp",
        "current_phase": {
            "phase_id": 0,
            "active_directions": ["north"],
            "status": "GREEN",
            "remaining_time": 30
        },
        "direction_metrics": {
            "north": {
                "vehicle_counts": {"car": 0, "bus": 0, "truck": 0, "bike": 0, "rickshaw": 0},
                "queue_length": 0,
                "vehicles_crossed": 0,
                "avg_wait_time": 0.0
            }
        },
        "overall_metrics": {
            "total_vehicles_passed": 0,
            "avg_wait_time_all_sides": 0.0,
            "throughput": 0.0,
            "avg_speed": 0.0,
            "cycle_time": 120
        }
    }
    
    with pytest.raises(ValueError, match="Invalid timestamp format"):
        SimulationDataModel(**invalid_data)
