# 🚦 Complete WebSocket Real-Time Traffic System Test Guide

## 🎯 Overview

This guide will help you test the complete WebSocket + Redis real-time traffic management system with realistic traffic simulation.

## 🚀 Quick Start (Complete Test)

### Step 1: Start Redis
```bash
docker run -d --name redis-traffic -p 6379:6379 redis:latest
```

### Step 2: Start Backend System
```bash
cd "d:\Projects\SIH Dashboard\Traffic Backend"
python start_complete_system.py
```

### Step 3: Start Frontend
```bash
cd "d:\Projects\SIH Dashboard\quantum-junction-gui-main"
npm run dev
```

### Step 4: Run Realistic Traffic Simulation
```bash
cd "d:\Projects\SIH Dashboard\Traffic Backend"
python run_full_test.py
```

## 🧪 Testing Scenarios

### 1. **Real-Time WebSocket Updates**

**What it tests**: Live traffic signal updates via WebSocket

**How to test**:
1. Open: `http://localhost:5173/test-websocket-realtime`
2. Verify WebSocket connection (green dot)
3. Watch traffic signals change every 2 seconds
4. Monitor message count increasing

**Expected behavior**:
- Connection status shows "🟢 Connected"
- Traffic signals update in real-time
- Message count increases every 2 seconds
- Phase information changes (North-South → East-West)

### 2. **Realistic Traffic Patterns**

**What it tests**: Dynamic traffic based on time of day

**Traffic patterns**:
- **Morning Rush (7-9 AM)**: High traffic (25-30 vehicles/min)
- **Midday (11 AM-2 PM)**: Moderate traffic (12-15 vehicles/min)
- **Evening Rush (5-7 PM)**: High traffic (20-30 vehicles/min)
- **Night (9 PM-6 AM)**: Low traffic (6-8 vehicles/min)

**How to test**:
1. Run simulation at different times of day
2. Watch vehicle queue numbers in simulation output
3. Observe different wait times and throughput

### 3. **Emergency Vehicle Scenarios**

**What it tests**: Emergency vehicle priority system

**How to test**:
1. Run simulation and wait for emergency (2% chance per cycle)
2. Look for "🚨 EMERGENCY" messages in simulation output
3. Check frontend shows emergency status
4. Verify emergency direction gets green light

**Expected behavior**:
- Emergency triggers randomly
- Affected direction gets immediate green light
- Other directions turn red
- Emergency lasts 30-90 seconds
- System returns to normal cycle

### 4. **Manual Override via WebSocket**

**What it tests**: Real-time manual signal control

**How to test**:
1. Go to WebSocket test page: `http://localhost:5173/test-websocket-realtime`
2. Click "Override [direction]" buttons
3. Watch signals change immediately
4. Check connection history for confirmation

**Expected behavior**:
- Signal changes immediately when button clicked
- WebSocket message sent and confirmed
- Connection history shows override message
- Frontend updates in real-time

### 5. **Performance & Metrics**

**What it tests**: System performance and environmental calculations

**Metrics to monitor**:
- **Throughput**: Vehicles processed per cycle
- **Wait Times**: Average wait time per direction
- **Fuel Savings**: Calculated fuel efficiency gains
- **CO2 Reduction**: Environmental impact calculations
- **Queue Management**: Vehicle accumulation and processing

**How to monitor**:
1. Watch simulation console output
2. Check `/api/v1/dashboard/live-metrics` endpoint
3. Monitor Redis pub/sub messages
4. Observe frontend metrics updates

## 🔧 Advanced Testing

### WebSocket Connection Testing

**Test WebSocket directly**:
```bash
# Install wscat if needed: npm install -g wscat
wscat -c ws://localhost:8000/api/ws/intersection/INT_001
```

**Send test messages**:
```json
{"type": "subscribe_updates"}
{"type": "manual_override", "direction": "north", "signal_state": "GREEN", "duration": 30}
{"type": "ping"}
```

### Redis Monitoring

**Monitor Redis pub/sub**:
```bash
docker exec redis-traffic redis-cli monitor
```

**Subscribe to intersection updates**:
```bash
docker exec redis-traffic redis-cli
SUBSCRIBE intersection_updates:INT_001
```

### API Testing

**Test REST endpoints**:
```bash
# Health check
curl http://localhost:8000/health

# WebSocket status
curl http://localhost:8000/api/ws/status

# Live metrics
curl http://localhost:8000/api/v1/dashboard/live-metrics

# Manual data ingestion
curl -X POST http://localhost:8000/api/v1/ingest/simulation \
  -H "Content-Type: application/json" \
  -d '{"data": {"simulation_id": "test", "timestamp": "2024-01-01T00:00:00Z", "intersection_id": "INT_001", "current_phase": {"phase_id": 1, "phase_name": "Test", "active_directions": ["north"], "remaining_time": 30, "cycle_time": 90}, "direction_metrics": {"north": {"vehicle_counts": {"cars": 10, "trucks": 2, "buses": 1, "motorcycles": 3}, "avg_wait_time": 15.5, "queue_length": 8, "throughput": 12, "avg_speed": 25.0}}, "overall_metrics": {"total_vehicles": 16, "avg_wait_time": 15.5, "throughput": 12, "avg_speed": 25.0, "fuel_efficiency": 85.0, "co2_emissions": 45.0, "cycle_time": 90}}}'
```

## 📊 Expected Test Results

### ✅ Success Indicators

1. **WebSocket Connection**: 
   - Green connection indicator
   - Continuous message flow (every 2 seconds)
   - No connection errors in browser console

2. **Real-Time Updates**:
   - Traffic signals change dynamically
   - Phase information updates correctly
   - Vehicle counts and queues change realistically

3. **Emergency Scenarios**:
   - Random emergency triggers (~2% chance)
   - Immediate signal priority changes
   - Frontend shows emergency status

4. **Manual Overrides**:
   - Instant signal changes via WebSocket
   - Confirmation messages in connection history
   - No delays or errors

5. **Performance Metrics**:
   - Realistic vehicle processing (0.5-0.6 vehicles/second)
   - Environmental calculations (fuel/CO2 savings)
   - Proper queue management

### ❌ Failure Indicators

1. **Connection Issues**:
   - Red connection indicator
   - WebSocket errors in console
   - No real-time updates

2. **Data Problems**:
   - Static or incorrect signal states
   - Missing or malformed data
   - No message count increases

3. **Performance Issues**:
   - Delayed updates (>3 seconds)
   - High CPU/memory usage
   - Redis connection failures

## 🐛 Troubleshooting

### WebSocket Not Connecting
```bash
# Check backend is running
curl http://localhost:8000/health

# Check WebSocket service
curl http://localhost:8000/api/ws/status

# Verify Redis is running
docker ps | grep redis-traffic
```

### No Real-Time Updates
```bash
# Check simulation is running
ps aux | grep realistic_traffic_simulator

# Monitor Redis messages
docker exec redis-traffic redis-cli monitor

# Check backend logs for errors
```

### Frontend Not Updating
1. Check browser console for errors
2. Verify WebSocket connection in Network tab
3. Check if hybrid hook is working
4. Ensure frontend dependencies are installed

### Performance Issues
```bash
# Check Redis memory usage
docker exec redis-traffic redis-cli info memory

# Monitor system resources
top -p $(pgrep -f "realistic_traffic_simulator")

# Check WebSocket connection count
curl http://localhost:8000/api/ws/status
```

## 🎉 Test Completion Checklist

- [ ] Redis server running
- [ ] Backend API responding
- [ ] WebSocket service active
- [ ] Frontend loading correctly
- [ ] WebSocket connection established
- [ ] Real-time signal updates working
- [ ] Emergency scenarios triggering
- [ ] Manual overrides functioning
- [ ] Performance metrics calculating
- [ ] No errors in browser console
- [ ] No errors in backend logs
- [ ] Redis pub/sub messages flowing

## 🚀 Next Steps

After successful testing:

1. **Production Deployment**: Use the production configuration
2. **Scaling**: Add multiple intersection support
3. **Monitoring**: Set up logging and alerting
4. **Integration**: Connect with real traffic sensors
5. **Optimization**: Fine-tune performance parameters

The system is now ready for real-world traffic management! 🚦✨
