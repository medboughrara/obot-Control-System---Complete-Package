# Mode Control Guide - Remote Control via TCP

## Overview

The robot client has been updated to start in a **WAITING** state and respond to mode commands from a remote server via TCP.

## How It Works

### Client Startup Flow

1. **Initialization Phase**
   - Connects to Arduino (motor control)
   - Connects to TCP Server
   - Opens Camera
   - **Waits for mode command** (does NOT load YOLO yet)

2. **Waiting State**
   - Client displays "WAITING FOR MODE COMMAND"
   - Camera is active but no processing
   - Ready to receive TCP commands

3. **Mode Activation**
   - Server sends `"mode": "auto"` → Client loads YOLO and starts object detection
   - Server sends `"mode": "manual"` → Client waits for F/B/L/R commands

## Server Commands

### From Server PC to Robot PC

The server sends JSON commands over TCP (port 5000):

#### 1. Switch to AUTO Mode
```json
{
  "type": "mode",
  "mode": "auto"
}
```
**Effect**: Robot loads YOLO and starts autonomous object detection

#### 2. Switch to MANUAL Mode
```json
{
  "type": "mode",
  "mode": "manual"
}
```
**Effect**: Robot waits for movement commands

#### 3. Send Movement Command (MANUAL mode only)
```json
{
  "type": "movement",
  "action": "F"
}
```
**Actions**: `F` (forward), `B` (backward), `L` (left), `R` (right), `S` (stop)
**Duration**: 2 seconds then auto-stop

### Example Usage from Server

```python
import socket
import json

def send_mode(sock, mode):
    """Send mode command to robot"""
    cmd = {"type": "mode", "mode": mode}
    sock.send(json.dumps(cmd).encode())

def send_move(sock, action):
    """Send movement command to robot"""
    cmd = {"type": "movement", "action": action}
    sock.send(json.dumps(cmd).encode())

# Connect to robot
robot_socket = socket.socket()
robot_socket.connect(('192.168.1.100', 5000))  # Robot IP

# Switch to AUTO mode
send_mode(robot_socket, 'auto')
time.sleep(2)

# Switch to MANUAL mode
send_mode(robot_socket, 'manual')

# Send movement commands
send_move(robot_socket, 'F')  # Move forward
time.sleep(3)
send_move(robot_socket, 'L')  # Turn left
time.sleep(3)
send_move(robot_socket, 'S')  # Stop
```

## Using the Robot Server

The included `robot_server.py` can send these commands:

```bash
# Start server
cd server
python robot_server.py
```

### Server Commands

```
# List connected robots
list

# Switch robot to AUTO mode
mode 0 auto

# Switch robot to MANUAL mode  
mode 0 manual

# Send movement command (manual mode)
move 0 F    # Forward
move 0 B    # Backward
move 0 L    # Left
move 0 R    # Right
move 0 S    # Stop

# Broadcast mode to all robots
broadcast auto
broadcast manual

# Exit
quit
```

## Running the System

### Terminal 1 - Start Server
```powershell
cd D:\robot_control_system\server
python robot_server.py
```

### Terminal 2 - Start Robot Client (Waiting Mode)
```powershell
cd D:\robot_control_system\client
python main_controller.py --server-host 192.168.1.100 --serial-port COM6
```

Output will show:
```
========== ROBOT CONTROL SYSTEM - WAITING FOR MODE COMMAND ==========

Initializing robot controller...
✓ Robot controller ready

Connecting to server...
✓ Connected to server at 192.168.1.100:5000
✓ Connected to server

✓ YOLO detector deferred (will load when AUTO mode activated)

Opening camera 0...
✓ Camera ready: 640x480 @ 30 FPS

Waiting for mode command from server...
Press 'q' to quit
```

### Terminal 3 - Control Robot (Example)
```powershell
# After starting client and server...

# In server terminal:
mode 0 auto    # Robot switches to AUTO mode
# Robot will load YOLO and start autonomous detection

# Later, switch to manual:
mode 0 manual  # Robot switches to MANUAL mode

# Send commands:
move 0 F       # Move forward
move 0 L       # Turn left
move 0 B       # Move back
move 0 S       # Stop
```

## Key Changes Made

1. **Client starts in WAITING state** - Not processing video until mode is set
2. **YOLO loading deferred** - Loads only when AUTO mode is activated (saves resources)
3. **Manual mode properly handles** - F/B/L/R commands with 2-second execution and auto-stop
4. **Mode switching responsive** - Switches between AUTO/MANUAL on server command

## State Flow

```
┌─────────────┐
│   WAITING   │  ← Client starts here
└──────┬──────┘
       │
       ├─ Server: mode=auto ──→ ┌────────┐
       │                        │ AUTO   │
       │                        │ (YOLO) │
       │                        └────┬───┘
       │                             │
       └─ Server: mode=manual ──→ ┌──┴────────────┐
                                  │ MANUAL        │
                                  │ Wait for F/B/L/R │
                                  └──────────────┘
```

## Notes

- **Default behavior**: Client waits for server command, doesn't start in AUTO mode
- **GPU support**: YOLO uses GPU if available (CUDA), falls back to CPU
- **Movement timing**: Manual commands execute for 2 seconds then auto-stop
- **Distance sensor**: Always active, displayed in both modes
- **Server offline**: Client can still be controlled manually locally (m key)

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Client doesn't connect to server | Check firewall, verify IP/port correct |
| YOLO fails to load | Ensure `yolo_files/` exists with model files |
| Commands not executing | Switch to MANUAL mode first with `mode 0 manual` |
| Arduino not found | Check COM port: `mode 0 manual` uses same port |

---

**Version**: 1.0  
**Last Updated**: December 15, 2025
