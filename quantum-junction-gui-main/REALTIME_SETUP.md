# Real-Time Frontend Setup Guide

## 🚀 Quick Start

### 1. Install Dependencies
```bash
cd "d:\Projects\SIH Dashboard\quantum-junction-gui-main"
npm install
```

### 2. Set Backend URL (Optional)
Create a `.env` file in the root directory:
```env
VITE_API_URL=http://localhost:8000
```

### 3. Start Frontend
```bash
npm run dev
```

### 4. Start Backend (In separate terminal)
```bash
cd "d:\Projects\SIH Dashboard\Traffic Backend"
python test_realtime_data.py
```

## 🔧 What's New

### Real-Time Features Added:
1. **useRealTimeTraffic Hook** - Fetches live data every 3 seconds
2. **Enhanced IntersectionView** - Shows live signal states with colors
3. **Real-time Status Display** - Connection status, metrics, and timestamps
4. **Animated Signal Lights** - Pulsing colors for active signals

### Components Updated:
- ✅ `IntersectionView.tsx` - Added real-time data integration
- ✅ `EnhancedIntersectionView.tsx` - Added real-time status header
- ✅ `LaneControl.tsx` - Enhanced signal light visuals
- ✅ `useRealTimeTraffic.ts` - New hook for backend communication

## 📊 Real-Time Data Flow

```
Backend (Port 8000) → Frontend Hook → Components → UI Updates
     ↓                    ↓              ↓           ↓
Live Metrics API    Every 3 seconds   State Update  Visual Refresh
```

## 🎯 Features

### Live Signal States
- **🔴 RED**: Inactive signal with gray color
- **🟡 YELLOW**: Caution signal with pulsing yellow
- **🟢 GREEN**: Active signal with pulsing green

### Real-Time Metrics
- Total vehicles at intersection
- Average wait time across all directions
- Average speed of traffic
- Fuel savings and environmental impact
- Signal cycle timing

### Connection Status
- **🟢 Connected**: Live data streaming
- **🔴 Disconnected**: No backend connection
- **🔄 Loading**: Fetching new data
- **⚠️ Error**: Connection or data issues

## 🧪 Testing

### Test Component
Use the test component to verify real-time connection:
```tsx
import TestRealTime from './src/test-realtime';

// Add to your page to test
<TestRealTime />
```

### Backend Test
Your backend simulator should show:
```
✅ GET /api/v1/dashboard/live-metrics - Status: 200
✅ GET /health - Status: 200
🚦 Signal States:
   n-straight: 🟢 (28s, 12 cars)
   s-straight: 🔴 (15s, 14 cars)
   e-straight: 🔴 (39s, 13 cars)
   w-straight: 🔴 (29s, 12 cars)
```

## 🔧 Troubleshooting

### Frontend Not Connecting
1. Check backend is running on `http://localhost:8000`
2. Verify CORS is enabled in backend
3. Check browser console for errors
4. Ensure `.env` file has correct `VITE_API_URL`

### No Real-Time Updates
1. Check `useRealTimeTraffic` hook is enabled
2. Verify `intervalMs` is set (default: 3000ms)
3. Check network tab for API calls
4. Ensure backend `/api/v1/dashboard/live-metrics` endpoint works

### Signal Colors Not Updating
1. Check `realTimeData.signals` array structure
2. Verify signal direction mapping (north/south/east/west)
3. Check `currentLight` state updates in components

## 📱 Usage

1. **Start Backend**: Run your traffic simulator
2. **Start Frontend**: Launch the React app
3. **View Dashboard**: Navigate to the main dashboard
4. **Monitor Live Data**: Watch real-time updates every 3 seconds
5. **Check Status**: Green wifi icon = connected, red = disconnected

## 🎨 Customization

### Change Update Frequency
```tsx
const { data } = useRealTimeTraffic({ 
  intervalMs: 5000 // 5 seconds instead of 3
});
```

### Different Intersection
```tsx
const { data } = useRealTimeTraffic({ 
  intersectionId: "INT_002" // Different intersection
});
```

### Disable Real-Time
```tsx
<IntersectionView 
  enableRealTime={false} // Disable real-time updates
  lanes={staticLanes}
/>
```

## 🚀 Next Steps

1. **WebSocket Integration**: For even faster updates
2. **Multiple Intersections**: Support for multiple intersection monitoring
3. **Historical Data**: Charts showing traffic patterns over time
4. **Alerts**: Notifications for traffic incidents or congestion
5. **Mobile Responsive**: Optimize for mobile traffic management

Your real-time traffic dashboard is now ready! 🎉
