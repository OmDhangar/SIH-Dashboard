#!/usr/bin/env python3
"""
Test Signal Timing Endpoint
Simple test to verify signal timing data is working correctly
"""

import time
import requests
from datetime import datetime

BACKEND_URL = "http://localhost:8000"

def test_signal_timing():
    """Test the signal timing endpoint"""
    print("🚦 Testing Signal Timing Endpoint")
    print("=" * 50)
    
    try:
        for i in range(10):  # Test 10 cycles
            response = requests.get(f"{BACKEND_URL}/api/v1/signals/timings", timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                current_phase = data["current_phase"]
                
                print(f"\n🔄 Test {i+1} - {datetime.now().strftime('%H:%M:%S')}")
                print(f"🚦 Phase {current_phase['phase_id']}: {', '.join(current_phase['active_directions'])}")
                print(f"⏱️  Time Remaining: {current_phase['time_remaining']}s")
                
                print("🚦 Signal States:")
                for signal in data["signals"]:
                    status_emoji = "🟢" if signal["current_light"] == "green" else "🔴"
                    print(f"   {signal['direction'].upper()}: {status_emoji} {signal['current_light'].upper()} ({signal['time_remaining']}s) - {signal['vehicle_count']} vehicles")
                
            else:
                print(f"❌ Error: {response.status_code}")
            
            time.sleep(3)  # Wait 3 seconds
            
    except Exception as e:
        print(f"❌ Error: {e}")

def test_live_metrics():
    """Test the live metrics endpoint"""
    print("\n📊 Testing Live Metrics Endpoint")
    print("=" * 50)
    
    try:
        response = requests.get(f"{BACKEND_URL}/api/v1/dashboard/live-metrics", timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Live Metrics OK")
            print(f"📊 Avg Wait Time: {data['wait_times']['overall_avg_wait_time']}s")
            print(f"🚗 Total Vehicles: {sum(item['total_vehicles'] for item in data['wait_times']['detailed_data'])}")
            print(f"🌱 Fuel Saved: {data['environmental_impact']['total_fuel_saved']}L")
        else:
            print(f"❌ Error: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

def main():
    print("🧪 Signal Timing Test Suite")
    print("=" * 50)
    
    # Test backend health
    try:
        response = requests.get(f"{BACKEND_URL}/health", timeout=5)
        if response.status_code == 200:
            print("✅ Backend is healthy")
        else:
            print("⚠️ Backend health check failed")
            return
    except:
        print("❌ Backend not available")
        print("Please start the backend server:")
        print("  python -m uvicorn fastapi_main:app --reload --port 8000")
        return
    
    # Test endpoints
    test_live_metrics()
    test_signal_timing()

if __name__ == "__main__":
    main()
