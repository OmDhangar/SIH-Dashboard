# Redis + WebSocket Setup Guide for Traffic Backend

This guide will help you set up and start the Redis server and WebSocket system for real-time traffic data streaming.

## Prerequisites

- Python 3.8+
- Redis server
- All Python dependencies installed

## 1. Install Redis Server

### Windows (Recommended - Using WSL2 or Docker)

#### Option A: Using Docker (Easiest)
```bash
# Pull Redis Docker image
docker pull redis:latest

# Run Redis server
docker run -d --name redis-traffic -p 6379:6379 redis:latest

# Verify Redis is running
docker ps
```

#### Option B: Using WSL2
```bash
# Install Redis in WSL2
sudo apt update
sudo apt install redis-server

# Start Redis server
sudo service redis-server start

# Test Redis connection
redis-cli ping
```

#### Option C: Windows Native (Using Memurai)
1. Download Memurai from https://www.memurai.com/
2. Install and start the service
3. Default port: 6379

### Linux/macOS
```bash
# Ubuntu/Debian
sudo apt update
sudo apt install redis-server
sudo systemctl start redis-server

# macOS (using Homebrew)
brew install redis
brew services start redis
```

## 2. Install Python Dependencies

Make sure you have the required Python packages:

```bash
pip install redis asyncio-redis fastapi uvicorn websockets
```

Or add to your `requirements.txt`:
```
redis==4.5.4
fastapi==0.104.1
uvicorn==0.24.0
websockets==11.0.3
```

## 3. Environment Configuration

Create or update your `.env` file:

```env
# Redis Configuration
REDIS_URL=redis://localhost:6379/0
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0

# WebSocket Configuration
WEBSOCKET_ENABLED=true
WEBSOCKET_HOST=0.0.0.0
WEBSOCKET_PORT=8000

# Traffic Backend Configuration
INTERSECTION_ID=INT_001
UPDATE_INTERVAL=1
```

## 4. Start the System

### Step 1: Start Redis Server
```bash
# If using Docker
docker start redis-traffic

# If using system Redis
sudo systemctl start redis-server  # Linux
brew services start redis          # macOS
# Or start Memurai service on Windows
```

### Step 2: Verify Redis Connection
```bash
# Test Redis connection
redis-cli ping
# Should return: PONG
```

### Step 3: Start the Enhanced FastAPI Backend
```bash
cd "d:\Projects\SIH Dashboard\Traffic Backend"

# Start the main FastAPI application with WebSocket support
python fastapi_main.py

# Or using uvicorn directly
python -m uvicorn fastapi_main:app --host 0.0.0.0 --port 8000 --reload
```

### Step 4: Start the Enhanced Simulation Service (Optional)
```bash
# In a separate terminal
cd "d:\Projects\SIH Dashboard\Traffic Backend"

# Start the enhanced simulation service
python enhanced_simulation_service.py
```

## 5. Testing the WebSocket Connection

### Test WebSocket Endpoint
```bash
# Test WebSocket connection using wscat (install with: npm install -g wscat)
wscat -c ws://localhost:8000/api/ws/intersection/INT_001
```

### Test Redis Pub/Sub
```bash
# In Redis CLI, subscribe to intersection updates
redis-cli
SUBSCRIBE intersection_updates:INT_001

# In another Redis CLI session, publish a test message
redis-cli
PUBLISH intersection_updates:INT_001 '{"test": "message"}'
```

## 6. API Endpoints

### WebSocket Endpoints
- `ws://localhost:8000/api/ws/intersection/{intersection_id}` - Real-time intersection data
- `GET /api/ws/status` - WebSocket service status
- `GET /api/ws/intersections/{intersection_id}/status` - Current cached status

### REST Endpoints (Enhanced)
- `POST /api/v1/ingest/simulation` - Ingest data (now publishes to WebSocket)
- `POST /api/ws/publish/{intersection_id}` - Manually publish realtime update

## 7. Monitoring and Debugging

### Check Redis Status
```bash
# Redis info
redis-cli info

# Monitor Redis commands
redis-cli monitor

# Check active connections
redis-cli client list
```

### Check WebSocket Connections
```bash
# Get WebSocket status
curl http://localhost:8000/api/ws/status
```

### View Logs
The application logs will show:
- Redis connection status
- WebSocket connection events
- Message publishing/receiving
- Error messages

## 8. Frontend Integration

### JavaScript WebSocket Client Example

```javascript
// Connect to WebSocket
const ws = new WebSocket('ws://localhost:8000/api/ws/intersection/INT_001');

ws.onopen = function(event) {
    console.log('Connected to traffic WebSocket');
    
    // Subscribe to updates
    ws.send(JSON.stringify({
        type: 'subscribe_updates'
    }));
};

ws.onmessage = function(event) {
    const data = JSON.parse(event.data);
    
    if (data.type === 'realtime_status') {
        updateTrafficUI(data.data);
    }
};

ws.onclose = function(event) {
    console.log('WebSocket connection closed');
    // Implement reconnection logic
};

ws.onerror = function(error) {
    console.error('WebSocket error:', error);
};

function updateTrafficUI(realtimeStatus) {
    // Update your UI with the realtime status
    const directions = realtimeStatus.directions;
    
    Object.keys(directions).forEach(direction => {
        const signal = directions[direction];
        updateSignalDisplay(direction, signal.signal_status, signal.remaining_time);
    });
}
```

## 9. Production Deployment

### Redis Configuration for Production
```bash
# Edit Redis configuration
sudo nano /etc/redis/redis.conf

# Key settings:
# bind 127.0.0.1 ::1
# port 6379
# maxmemory 256mb
# maxmemory-policy allkeys-lru
```

### Systemd Service (Linux)
Create `/etc/systemd/system/traffic-backend.service`:
```ini
[Unit]
Description=Traffic Backend WebSocket Service
After=network.target redis.service

[Service]
Type=simple
User=your-user
WorkingDirectory=/path/to/traffic/backend
Environment=PATH=/path/to/venv/bin
ExecStart=/path/to/venv/bin/python fastapi_main.py
Restart=always

[Install]
WantedBy=multi-user.target
```

## 10. Troubleshooting

### Common Issues

1. **Redis Connection Failed**
   ```bash
   # Check if Redis is running
   sudo systemctl status redis-server
   
   # Check Redis logs
   sudo journalctl -u redis-server
   ```

2. **WebSocket Connection Refused**
   - Verify FastAPI is running on correct port
   - Check firewall settings
   - Ensure CORS is properly configured

3. **No Real-time Updates**
   - Check Redis pub/sub channels
   - Verify simulation service is publishing
   - Check WebSocket client subscriptions

4. **High Memory Usage**
   - Configure Redis memory limits
   - Implement data expiration policies
   - Monitor connection counts

### Performance Tuning

1. **Redis Optimization**
   ```bash
   # Set memory policy
   redis-cli CONFIG SET maxmemory-policy allkeys-lru
   
   # Set expiration for keys
   redis-cli CONFIG SET notify-keyspace-events Ex
   ```

2. **WebSocket Optimization**
   - Limit concurrent connections
   - Implement connection pooling
   - Use message compression

## 11. Security Considerations

1. **Redis Security**
   - Enable authentication: `requirepass your-password`
   - Bind to specific interfaces
   - Use SSL/TLS for production

2. **WebSocket Security**
   - Implement authentication
   - Validate message origins
   - Rate limiting

## Next Steps

1. Start Redis server
2. Run the FastAPI application
3. Test WebSocket connections
4. Integrate with your frontend
5. Monitor performance and logs

For additional help, check the application logs and Redis documentation.
