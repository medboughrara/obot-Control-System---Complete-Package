"""
TCP Client Module for Robot Control System
Handles communication with remote server for auto/manual mode switching and commands
"""
import socket
import json
import threading
import time
import sys

class TCPRobotClient:
    def __init__(self, server_host='localhost', server_port=5000, timeout=5):
        """Initialize TCP client for robot control"""
        self.server_host = server_host
        self.server_port = server_port
        self.timeout = timeout
        self.socket = None
        self.connected = False
        self.running = True
        self.mode = 'waiting'  # Start in waiting state, not auto
        self.last_command = None
        self.reconnect_thread = None
        
    def connect(self):
        """Connect to the TCP server"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.settimeout(self.timeout)
            self.socket.connect((self.server_host, self.server_port))
            self.connected = True
            print(f"✓ Connected to server at {self.server_host}:{self.server_port}")
            
            # Start listening thread
            self.listen_thread = threading.Thread(target=self._listen_to_server, daemon=True)
            self.listen_thread.start()
            return True
        except Exception as e:
            print(f"✗ Connection failed: {e}")
            self.connected = False
            return False
    
    def disconnect(self):
        """Disconnect from server"""
        self.running = False
        self.connected = False
        try:
            if self.socket:
                self.socket.close()
            print("Disconnected from server")
        except Exception as e:
            print(f"Error during disconnect: {e}")
    
    def _listen_to_server(self):
        """Background thread to listen for server messages"""
        while self.running and self.connected:
            try:
                data = self.socket.recv(1024).decode('utf-8')
                if not data:
                    print("Server closed connection")
                    self.connected = False
                    self._attempt_reconnect()
                    break
                
                # Parse JSON command
                try:
                    command = json.loads(data)
                    self._process_command(command)
                except json.JSONDecodeError:
                    print(f"Invalid JSON received: {data}")
            except socket.timeout:
                continue
            except Exception as e:
                print(f"Error receiving data: {e}")
                self.connected = False
                self._attempt_reconnect()
                break
    
    def _process_command(self, command):
        """Process incoming command from server"""
        try:
            cmd_type = command.get('type')
            
            if cmd_type == 'mode':
                # Mode switching command
                new_mode = command.get('mode', 'auto')
                if new_mode in ['auto', 'manual']:
                    self.mode = new_mode
                    print(f"Mode switched to: {self.mode.upper()}")
                    self.send_acknowledgment(f"Mode changed to {new_mode}")
                else:
                    print(f"Invalid mode: {new_mode}")
            
            elif cmd_type == 'movement':
                # Manual movement command
                movement = command.get('action')
                if movement in ['F', 'B', 'L', 'R', 'S']:
                    self.last_command = movement
                    print(f"Received movement command: {movement}")
                    self.send_acknowledgment(f"Command {movement} received")
                else:
                    print(f"Invalid movement: {movement}")
            
            elif cmd_type == 'ping':
                # Server ping (keepalive)
                self.send_acknowledgment("pong")
            
            elif cmd_type == 'shutdown':
                # Server shutdown command
                print("Server requested shutdown")
                self.running = False
                self.connected = False
            
            else:
                print(f"Unknown command type: {cmd_type}")
        
        except Exception as e:
            print(f"Error processing command: {e}")
    
    def send_acknowledgment(self, message):
        """Send acknowledgment back to server"""
        try:
            if self.connected and self.socket:
                response = json.dumps({
                    'type': 'ack',
                    'message': message,
                    'timestamp': time.time()
                })
                self.socket.send(response.encode('utf-8'))
        except Exception as e:
            print(f"Error sending acknowledgment: {e}")
    
    def send_status(self, status_data):
        """Send robot status to server"""
        try:
            if self.connected and self.socket:
                message = json.dumps({
                    'type': 'status',
                    'mode': self.mode,
                    'data': status_data,
                    'timestamp': time.time()
                })
                self.socket.send(message.encode('utf-8'))
        except Exception as e:
            print(f"Error sending status: {e}")
    
    def get_mode(self):
        """Get current mode"""
        return self.mode
    
    def get_last_command(self):
        """Get last received command (for manual mode)"""
        cmd = self.last_command
        self.last_command = None  # Clear after reading
        return cmd
    
    def is_connected(self):
        """Check if connected to server"""
        return self.connected
    
    def _attempt_reconnect(self):
        """Attempt to reconnect to server with exponential backoff"""
        retry_count = 0
        max_retries = 5
        base_delay = 2
        
        while not self.connected and self.running and retry_count < max_retries:
            retry_count += 1
            delay = base_delay * (2 ** (retry_count - 1))
            print(f"Attempting to reconnect in {delay} seconds... (Attempt {retry_count}/{max_retries})")
            time.sleep(delay)
            
            if self.connect():
                print("✓ Reconnected successfully")
                break
        
        if not self.connected and self.running:
            print("✗ Failed to reconnect after max retries. Continuing in offline mode.")
    
    def send_telemetry(self, distance, detections, fps):
        """Send robot telemetry data to server"""
        try:
            if self.connected and self.socket:
                telemetry = json.dumps({
                    'type': 'telemetry',
                    'distance': distance,
                    'detections_count': len(detections),
                    'fps': fps,
                    'timestamp': time.time()
                })
                self.socket.send(telemetry.encode('utf-8'))
        except Exception as e:
            print(f"Error sending telemetry: {e}")


if __name__ == "__main__":
    # Test the TCP client
    print("TCP Robot Client Test")
    print("=" * 50)
    
    # Parse command line arguments
    if len(sys.argv) > 1:
        server_host = sys.argv[1]
    else:
        server_host = 'localhost'
    
    if len(sys.argv) > 2:
        server_port = int(sys.argv[2])
    else:
        server_port = 5000
    
    # Create and connect client
    client = TCPRobotClient(server_host=server_host, server_port=server_port)
    
    if client.connect():
        print("\nConnected successfully!")
        print("Listening for commands (Press Ctrl+C to exit)...")
        
        try:
            while client.running:
                time.sleep(0.1)
                if client.get_last_command():
                    print(f"Got command: {client.get_last_command()}")
        except KeyboardInterrupt:
            print("\nShutting down...")
    else:
        print("Failed to connect to server")
    
    client.disconnect()
