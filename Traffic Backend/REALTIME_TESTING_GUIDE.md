# 🚦 Real-Time Traffic Testing Guide

## 🎯 Overview

This guide provides comprehensive testing tools for your real-time traffic dashboard integration between the backend and frontend.

## 📁 Test Files Created

### 1. **`test_frontend_realtime.py`** ⭐ **RECOMMENDED**
Complete integration tester that:
- ✅ Generates realistic traffic data
- ✅ Tests data ingestion endpoints
- ✅ Tests all frontend API endpoints
- ✅ Provides detailed status and metrics
- ✅ Shows success/failure rates

### 2. **`realtime_traffic_simulator.py`**
Advanced traffic simulator that:
- 🚦 Simulates realistic 4-phase traffic signals
- 📊 Generates time-based traffic patterns (peak/normal/low)
- 🔄 Sends data to backend ingestion endpoints
- 📈 Tracks fuel savings and environmental metrics

### 3. **`frontend_data_simulator.py`**
Frontend-focused simulator that:
- 🎨 Provides data directly for frontend testing
- 🔄 Simulates signal phase changes
- 📊 Generates live metrics data
- 🧪 Tests backend endpoint availability

### 4. **`run_realtime_test.bat`**
Easy-to-use batch file for Windows users to run any test.

## 🚀 Quick Start

### Step 1: Start Your Backend
```bash
cd "d:\Projects\SIH Dashboard\Traffic Backend"
python -m uvicorn fastapi_main:app --reload --host 0.0.0.0 --port 8000
```

### Step 2: Run the Complete Test (Recommended)
```bash
# Option A: Use batch file (Windows)
run_realtime_test.bat

# Option B: Run directly
python test_frontend_realtime.py
```

### Step 3: Start Your Frontend
```bash
cd "d:\Projects\SIH Dashboard\quantum-junction-gui-main"
npm run dev
```

### Step 4: View Real-Time Dashboard
Open `http://localhost:5173` and watch live updates every 3 seconds!

## 📊 What Each Test Does

### Complete Integration Test (`test_frontend_realtime.py`)
```
🔄 Cycle 1 - 16:45:23
🚦 Phase 0: north, south (30s)
📊 Metrics: 21 passed | 26.1s wait | 32.4 km/h
🚦 Direction Status:
   NORTH: 🟢 17 vehicles | Queue: 5 | Wait: 22.5s
   SOUTH: 🟢 13 vehicles | Queue: 4 | Wait: 18.3s
   EAST: 🔴 24 vehicles | Queue: 8 | Wait: 35.7s
   WEST: 🔴 16 vehicles | Queue: 6 | Wait: 28.9s

🧪 Testing Endpoints:
✅ Ingestion successful
✅ Health Check: OK
✅ Live Metrics: OK
✅ Performance Comparison: OK
✅ Wait Times Analytics: OK
✅ Environmental Impact: OK

📊 Success Rate: 6/6 (100.0%)
```

### Real-Time Traffic Simulator (`realtime_traffic_simulator.py`)
```
🔄 Cycle 1 - 16:45:23
🚦 Phase changed to: ['north', 'south']
📊 Total Vehicles: 45
⏱️  Avg Wait: 22.9s | Speed: 28.5 km/h | Throughput: 0.75 v/min
🚦 Direction Status:
   NORTH: 🟢 12 vehicles, Queue: 5, Wait: 25.0s
   SOUTH: 🟢 10 vehicles, Queue: 4, Wait: 22.0s
   EAST: 🔴 15 vehicles, Queue: 7, Wait: 30.0s
   WEST: 🔴 13 vehicles, Queue: 6, Wait: 28.0s
✅ Data sent successfully
```

## 🎛️ Configuration Options

### Change Update Frequency
```python
UPDATE_INTERVAL = 5  # Change from 3 to 5 seconds
```

### Enable/Disable Data Ingestion
```python
ENABLE_DATA_INGESTION = False  # Only test frontend endpoints
```

### Different Backend URL
```python
BACKEND_URL = "http://192.168.1.100:8000"  # Remote backend
```

## 🔧 Troubleshooting

### Backend Not Available
```
❌ Backend not available: Connection refused
```
**Solution**: Start your FastAPI backend server first.

### Frontend Not Updating
1. Check browser console for errors
2. Verify backend endpoints are responding
3. Check network tab for API calls
4. Ensure real-time hook is enabled

### Data Not Ingesting
```
❌ Ingestion failed: 422
```
**Solution**: Check your data model format matches the backend expectations.

### CORS Issues
```
❌ CORS policy error
```
**Solution**: Ensure CORS is enabled in your FastAPI backend.

## 📈 Expected Frontend Behavior

When tests are running, your frontend should show:

### Real-Time Status Header
```
🟢 Real-time Data: Connected    🕐 4:45:23 PM    🔄
Total Vehicles: 45 | Avg Wait: 22.9s | Avg Speed: 28.5 km/h | Cycle Time: 120s
```

### Live Signal States
- **🟢 GREEN signals**: Pulsing green lights with countdown timers
- **🔴 RED signals**: Gray lights with wait times
- **Vehicle counts**: Updating every 3 seconds
- **Queue lengths**: Real-time queue information

### Connection Indicators
- **🟢 Connected**: Green wifi icon, live data flowing
- **🔴 Disconnected**: Red wifi icon, no updates
- **🔄 Loading**: Spinning refresh icon during updates

## 🧪 Testing Scenarios

### 1. Normal Traffic Flow
Run `test_frontend_realtime.py` for realistic traffic patterns.

### 2. Peak Hour Simulation
Modify traffic rates in the simulator:
```python
self.base_traffic_rates = {
    "north": {"peak": 35, "normal": 25, "low": 15},  # Increased rates
    # ...
}
```

### 3. Emergency Scenarios
Add emergency vehicle simulation:
```python
if random.random() < 0.1:  # 10% chance
    # Trigger emergency override
    emergency_direction = random.choice(["north", "south", "east", "west"])
    # Override signal for emergency vehicle
```

### 4. Network Interruption
Stop the backend server while frontend is running to test disconnection handling.

## 📊 Performance Metrics

### Expected Performance
- **Update Frequency**: 3 seconds
- **API Response Time**: < 100ms
- **Data Accuracy**: 100% for signal states
- **Connection Stability**: > 99% uptime

### Monitoring
```python
# Success rate tracking
success_rate = (successful_requests / total_requests) * 100
print(f"Success Rate: {success_rate:.1f}%")
```

## 🎯 Next Steps

1. **Run Complete Test**: Use `test_frontend_realtime.py`
2. **Verify Frontend**: Check real-time updates in browser
3. **Monitor Performance**: Watch success rates and response times
4. **Customize Scenarios**: Modify traffic patterns as needed
5. **Deploy**: Move to production with real traffic data

## 🚀 Production Deployment

For production use:

1. **Replace Simulators**: Connect to real traffic sensors
2. **Add Authentication**: Secure API endpoints
3. **Enable Logging**: Add comprehensive logging
4. **Monitor Performance**: Set up monitoring and alerts
5. **Scale Backend**: Use load balancers for high traffic

Your real-time traffic dashboard testing suite is now complete! 🎉

## 📞 Support

If you encounter issues:
1. Check this guide first
2. Verify all dependencies are installed
3. Ensure backend and frontend are running
4. Check console logs for errors
5. Test individual components separately
