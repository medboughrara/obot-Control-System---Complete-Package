# Robot Control System - Auto/Manual Mode with TCP Server Integration

Complete system for controlling a robot via TCP server with two operational modes:
- **AUTO Mode**: Autonomous object detection and avoidance using YOLO
- **MANUAL Mode**: Remote control via TCP commands from server

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Remote TCP Server                        │
│              (robot_server.py on PC/Server)                 │
│  - Accepts multiple robot client connections               │
│  - Sends mode commands (AUTO/MANUAL)                        │
│  - Sends movement commands (F/B/L/R/S)                      │
│  - Receives telemetry and status updates                    │
└─────────────────────────┬───────────────────────────────────┘
                          │ TCP Socket
                          │ (Port 5000)
                          │
┌─────────────────────────▼───────────────────────────────────┐
│             Robot Client (main_controller.py)               │
│                 on Raspberry Pi / PC                        │
├─────────────────────────────────────────────────────────────┤
│ ┌──────────────────┐  ┌──────────────────┐                 │
│ │  TCP Client      │  │  Object Detector │                 │
│ │ (tcp_client.py)  │  │  (YOLO + CUDA)   │                 │
│ └──────────┬───────┘  └────────┬─────────┘                 │
│            │                    │                           │
│ ┌──────────▼──────────────────▼─────────┐                 │
│ │   Main Robot System                   │                 │
│ │ (main_controller.py)                  │                 │
│ │ - Mode switching logic                │                 │
│ │ - AUTO/MANUAL decision tree           │                 │
│ └──────────┬───────────────────────────┘                 │
│            │                                              │
│ ┌──────────▼───────────────────────────┐                 │
│ │  Robot Controller                    │                 │
│ │ (robot_controller.py)                │                 │
│ │ - Serial interface to Arduino        │                 │
│ │ - Movement commands (F/B/L/R/S)      │                 │
│ └──────────┬───────────────────────────┘                 │
│            │ Serial (COM6 / /dev/ttyACM0)                │
└────────────┼───────────────────────────────────────────────┘
             │
             ▼
        ┌─────────────┐
        │   Arduino   │
        │   Motor     │
        │   Control   │
        └─────────────┘
```

## Components

### 1. **tcp_client.py** - TCP Client Module
Handles all server communication with automatic reconnection.

**Features:**
- Connects to remote TCP server
- Receives commands (mode switching, movement)
- Sends telemetry (distance, detections, FPS)
- Automatic reconnection with exponential backoff
- JSON-based protocol

**Methods:**
- `connect()` - Connect to server
- `disconnect()` - Close connection
- `send_status(data)` - Send status update
- `send_telemetry(distance, detections, fps)` - Send sensor data
- `get_mode()` - Get current mode (auto/manual)
- `get_last_command()` - Get latest movement command

### 2. **robot_controller.py** - Robot Controller Module
Low-level interface to Arduino via serial port.

**Features:**
- Serial communication with Arduino
- Distance sensor reading (background thread)
- Movement command execution
- Timed commands with automatic stop

**Methods:**
- `move_forward(duration)` - Move forward
- `move_backward(duration)` - Move backward
- `turn_left(duration)` - Turn left
- `turn_right(duration)` - Turn right
- `stop()` - Emergency stop
- `execute_command(cmd, duration)` - Generic command executor

### 3. **main_controller.py** - Main Orchestrator
Integrates TCP client, object detection, and robot control.

**Features:**
- AUTO mode: Autonomous navigation with object avoidance
- MANUAL mode: Remote control via server commands
- Dynamic mode switching
- Real-time telemetry to server
- FPS monitoring
- Camera integration

**Run:**
```powershell
python .\main_controller.py [options]

Options:
  --server-host HOST        Server hostname (default: localhost)
  --server-port PORT        Server port (default: 5000)
  --camera INDEX            Camera index (default: 0)
  --serial-port PORT        Arduino serial port (default: COM6)

Examples:
  python .\main_controller.py                              # Local test
  python .\main_controller.py --server-host 192.168.1.100 # Remote server
  python .\main_controller.py --serial-port COM3          # Different COM port
```

### 4. **robot_server.py** - TCP Server
Example server implementation for controlling robots.

**Features:**
- Multi-client support
- Interactive command interface
- Mode switching (AUTO/MANUAL)
- Movement command sending
- Telemetry reception

**Run:**
```powershell
python .\robot_server.py [options]

Options:
  --host HOST    Bind address (default: 0.0.0.0 - all interfaces)
  --port PORT    Port number (default: 5000)

Examples:
  python .\robot_server.py                 # Listen on all interfaces
  python .\robot_server.py --port 8000    # Use port 8000
```

## Communication Protocol (JSON)

### Server → Client Messages

**Mode Switching:**
```json
{
  "type": "mode",
  "mode": "auto"  // or "manual"
}
```

**Movement Command (Manual Mode):**
```json
{
  "type": "movement",
  "action": "F"  // F=Forward, B=Backward, L=Left, R=Right, S=Stop
}
```

**Ping (Keepalive):**
```json
{
  "type": "ping"
}
```

### Client → Server Messages

**Acknowledgment:**
```json
{
  "type": "ack",
  "message": "Mode changed to auto",
  "timestamp": 1702699560.123
}
```

**Telemetry (Auto Mode):**
```json
{
  "type": "telemetry",
  "distance": 45.2,
  "detections_count": 2,
  "fps": 28.5,
  "timestamp": 1702699560.123
}
```

**Status:**
```json
{
  "type": "status",
  "mode": "manual",
  "data": {...},
  "timestamp": 1702699560.123
}
```

## Usage Examples

### Setup 1: Local Testing (Same PC)

**Terminal 1 - Start Server:**
```powershell
python .\robot_server.py
```

**Terminal 2 - Start Robot Client:**
```powershell
python .\main_controller.py --server-host localhost --serial-port COM6
```

**In Server Terminal:**
```
server> list
Connected clients: 1
  [0] 127.0.0.1:12345 - Mode: auto

server> mode 0 manual
Sent mode 'manual' to client 0

server> move 0 F
Sent command 'F' to client 0

server> mode 0 auto
Sent mode 'auto' to client 0

server> quit
```

### Setup 2: Remote Server (Different Network)

**On Server PC (e.g., 192.168.1.100):**
```powershell
python .\robot_server.py --host 0.0.0.0 --port 5000
```

**On Robot PC:**
```powershell
python .\main_controller.py --server-host 192.168.1.100 --server-port 5000
```

### Setup 3: Multiple Robots

**Server PC - Single Server:**
```powershell
python .\robot_server.py
```

**Robot 1 PC:**
```powershell
python .\main_controller.py --serial-port COM3 --camera 0
```

**Robot 2 PC:**
```powershell
python .\main_controller.py --serial-port COM4 --camera 1
```

**Control Multiple Robots:**
```
server> list
Connected clients: 2
  [0] 192.168.1.10:12345 - Mode: auto
  [1] 192.168.1.11:12346 - Mode: auto

server> mode 0 manual
server> move 0 F
server> mode 0 auto
server> mode 1 manual
server> move 1 B
```

## AUTO Mode Logic

When server sends `{"type": "mode", "mode": "auto"}`:

1. **Distance < 20cm**: Emergency stop, move backward
2. **Distance 20-40cm**: Warning state
   - If object detected: Turn away from it
   - If no object: Move backward
3. **Distance > 40cm**: Safe navigation
   - If objects detected: Navigate around them
   - If no objects: Move forward safely

Checks are made every 2.5 seconds with 2-second movement duration.

## MANUAL Mode Logic

When server sends `{"type": "mode", "mode": "manual"}`:

1. Client continuously listens for movement commands
2. When command received (F/B/L/R/S): Execute immediately
3. All decisions controlled by server
4. Telemetry still sent for monitoring

## Keyboard Shortcuts (Client)

- **q**: Quit application
- **m**: Toggle mode locally (for testing)

## Error Handling

- **Server Disconnection**: Automatic reconnection with exponential backoff (2s, 4s, 8s, ...)
- **Serial Port Error**: Attempts automatic reconnection
- **Camera Error**: Falls back to offline mode
- **JSON Error**: Logs error and continues

## Requirements

```
opencv-contrib-python>=4.8.0
numpy>=1.21.0
pyserial>=3.5
```

Install with:
```powershell
pip install opencv-contrib-python numpy pyserial
```

## Troubleshooting

### Server Not Found
- Verify server is running: `python .\robot_server.py`
- Check firewall allows port 5000
- Verify correct IP/hostname in client

### Serial Port Issues
- Find available ports: `Get-Content COM* | Get-WmiObject Win32_SerialPort`
- Update `--serial-port COM3` with correct port

### Connection Timeout
- Increase network timeout in `tcp_client.py`
- Check network connectivity

### CUDA Not Detected
- Run `python .\diagnose_cuda.py`
- Falls back to CPU automatically if GPU unavailable

## Architecture Notes

The system is designed to be modular:
- **tcp_client.py**: Can be imported into any Python application
- **robot_controller.py**: Can be used standalone for Arduino control
- **main_controller.py**: Complete integrated solution
- **robot_server.py**: Example server; replace with your own

## Future Enhancements

- [ ] Web dashboard for monitoring
- [ ] SSL/TLS encryption for server communication
- [ ] Database logging for telemetry
- [ ] Multi-mode scheduling
- [ ] Obstacle mapping and path planning
- [ ] Video streaming to server
- [ ] Advanced authentication
