# SIH Traffic Dashboard - Troubleshooting Guide

## Issue: Frontend Shows "Irregular Simulation" and Random Timer Updates

### Root Cause
The frontend dashboard displays irregular simulation behavior due to a **fallback mechanism** in the data flow. When the WebSocket connection fails or the backend stops sending real data, the frontend falls back to generating random values for traffic metrics.

### Data Flow Overview
```
Backend WebSocket (Primary) → Frontend useWebSocketTraffic → useHybridTrafficData → Dashboard
                     ↓ (if fails)
Backend REST API (Fallback) → Frontend useRealTimeTraffic → Random Data Generation
```

## Quick Fixes Applied

### 1. ✅ Removed Random Data Generation
**File:** `quantum-junction-gui-main/src/hooks/useRealTimeTraffic.ts`
- **Changed:** Random values (`Math.floor(Math.random() * ...)`) replaced with `0` or actual data
- **Effect:** No more fake simulation when backend is down

### 2. ✅ Enhanced Data Validation
**File:** `quantum-junction-gui-main/src/hooks/useHybridTrafficData.ts`
- **Added:** Validation to check if polling data has meaningful values
- **Effect:** Only shows data when it's actually valid, not random

### 3. ✅ Added Connection Status Component
**File:** `quantum-junction-gui-main/src/components/ConnectionStatus.tsx`
- **Added:** Detailed connection status display
- **Effect:** Clear visibility into WebSocket and polling connection states

### 4. ✅ Updated Dashboard UI
**File:** `quantum-junction-gui-main/src/components/TrafficDashboard.tsx`
- **Added:** Connection status component when there are issues
- **Effect:** Better user feedback about connection problems

## Service Health Check

### Run the Diagnostic Script
```bash
cd "Traffic Backend"
python check_services.py
```

This will check:
- ✅ Port availability (8000, 6379, 5173)
- ✅ Redis connection
- ✅ FastAPI backend health
- ✅ API endpoint responses
- ✅ WebSocket connectivity
- ✅ Process status

## Starting Services Correctly

### 1. Start Backend
```bash
cd "Traffic Backend"
python start_backend.py
```

### 2. Start Frontend
```bash
cd quantum-junction-gui-main
npm run dev
```

### 3. Start Redis (Optional but Recommended)
**Windows:**
- Download Redis from https://redis.io/download
- Run `redis-server.exe`

**Linux/Mac:**
```bash
sudo systemctl start redis
# or
redis-server
```

## Common Issues & Solutions

### Issue: WebSocket Connection Fails
**Symptoms:** Dashboard shows "Connection Error" or falls back to polling
**Solutions:**
1. Check if backend is running on port 8000
2. Verify Redis is running (required for WebSocket features)
3. Check firewall settings
4. Review browser console for WebSocket errors

### Issue: Backend API Returns Empty Data
**Symptoms:** Dashboard shows all zeros, no traffic data
**Solutions:**
1. Check if `USE_REAL_DB=True` in backend environment
2. Verify database connection if using real DB
3. Check backend logs for ingestion errors
4. Ensure simulation data is being sent to `/api/v1/ingest/simulation`

### Issue: Frontend Shows "No Data Available"
**Symptoms:** Dashboard displays empty state or connection warnings
**Solutions:**
1. Verify backend is accessible at `http://localhost:8000`
2. Check `VITE_API_URL` environment variable in frontend
3. Test API endpoints manually: `http://localhost:8000/api/v1/dashboard/live-metrics`
4. Review network tab in browser developer tools

### Issue: Random/Inconsistent Data Updates
**Symptoms:** Timer values jumping randomly, unrealistic traffic patterns
**Solutions:**
1. ✅ **Fixed:** Random data generation removed from `useRealTimeTraffic.ts`
2. Check if backend is sending consistent WebSocket messages
3. Verify data ingestion pipeline is working correctly
4. Monitor connection status component for data source information

## Environment Variables

### Frontend (.env)
```bash
VITE_API_URL=http://localhost:8000
```

### Backend
```bash
USE_REAL_DB=False  # Set to True for database integration
WEBSOCKET_ENABLED=True  # Requires Redis
REDIS_URL=redis://localhost:6379
```

## Testing WebSocket Connection

### Manual WebSocket Test
Use the test component at: `http://localhost:5173/test-websocket-realtime`

This component provides:
- Real-time connection status
- Message count tracking
- Raw WebSocket data display
- Manual override testing
- Connection history

### Browser Console Testing
```javascript
// Test WebSocket connection directly
const ws = new WebSocket('ws://localhost:8000/api/ws/intersection/INT_001');
ws.onopen = () => console.log('Connected');
ws.onmessage = (event) => console.log('Message:', JSON.parse(event.data));
ws.send(JSON.stringify({type: 'subscribe_updates'}));
```

## Monitoring Data Flow

### Check Backend Logs
```bash
# In Traffic Backend directory
python fastapi_main.py
# Watch for WebSocket connection messages and data publishing logs
```

### Check Frontend Console
1. Open browser developer tools (F12)
2. Go to Console tab
3. Look for WebSocket connection messages
4. Monitor network requests to API endpoints

### Verify Data Sources
The dashboard now shows which data source is active:
- **WebSocket (Real-time):** Green indicator, live updates
- **Polling (Fallback):** Yellow indicator, 3-second intervals
- **No Connection:** Red indicator, troubleshooting tips shown

## Performance Optimization

### Reduce Polling Frequency
In `useHybridTrafficData.ts`, increase `pollingInterval`:
```typescript
pollingInterval: 10000, // 10 seconds instead of 3
```

### Disable Fallback Polling
```typescript
fallbackToPolling: false, // Only use WebSocket
```

### WebSocket Reconnection Settings
In `useWebSocketTraffic.ts`:
```typescript
reconnectInterval: 5000,     // 5 seconds between attempts
maxReconnectAttempts: 10,    // More retry attempts
```

## Contact & Support

If issues persist after following this guide:

1. **Check Logs:** Review both frontend (browser console) and backend (terminal) logs
2. **Run Diagnostics:** Use `python check_services.py` for comprehensive health check
3. **Test Components:** Use the WebSocket test page for isolated testing
4. **Monitor Status:** Watch the connection status component for real-time feedback

The fixes applied should eliminate the irregular simulation behavior and provide clear feedback about the actual connection state.
