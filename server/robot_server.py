"""
Example TCP Server for Robot Control
Use this to test the auto/manual mode switching and command sending
"""
import socket
import json
import threading
import time
import sys


class RobotServer:
    def __init__(self, host='0.0.0.0', port=5000):
        """Initialize TCP server"""
        self.host = host
        self.port = port
        self.server_socket = None
        self.running = True
        self.clients = []
        self.client_modes = {}
        
    def start(self):
        """Start the server"""
        try:
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(5)
            print(f"✓ Server started on {self.host}:{self.port}")
            print("Waiting for robot clients...\n")
            
            # Start accepting connections
            self.accept_thread = threading.Thread(target=self._accept_connections, daemon=True)
            self.accept_thread.start()
        
        except Exception as e:
            print(f"✗ Server error: {e}")
            return False
        
        return True
    
    def _accept_connections(self):
        """Accept incoming client connections"""
        while self.running:
            try:
                client_socket, address = self.server_socket.accept()
                print(f"✓ New connection from {address[0]}:{address[1]}")
                
                self.clients.append(client_socket)
                self.client_modes[client_socket] = 'auto'
                
                # Start handling this client
                client_thread = threading.Thread(
                    target=self._handle_client,
                    args=(client_socket, address),
                    daemon=True
                )
                client_thread.start()
            
            except Exception as e:
                if self.running:
                    print(f"Error accepting connection: {e}")
    
    def _handle_client(self, client_socket, address):
        """Handle individual client communication"""
        try:
            client_id = f"{address[0]}:{address[1]}"
            client_socket.settimeout(5)
            
            while self.running:
                try:
                    data = client_socket.recv(1024).decode('utf-8')
                    if not data:
                        break
                    
                    try:
                        message = json.loads(data)
                        self._process_client_message(client_socket, client_id, message)
                    except json.JSONDecodeError:
                        print(f"Invalid JSON from {client_id}: {data}")
                
                except socket.timeout:
                    continue
                except Exception as e:
                    print(f"Error receiving from {client_id}: {e}")
                    break
        
        except Exception as e:
            print(f"Client handler error: {e}")
        
        finally:
            if client_socket in self.clients:
                self.clients.remove(client_socket)
            if client_socket in self.client_modes:
                del self.client_modes[client_socket]
            client_socket.close()
            print(f"Client {client_id} disconnected")
    
    def _process_client_message(self, client_socket, client_id, message):
        """Process message from client"""
        msg_type = message.get('type')
        
        if msg_type == 'ack':
            print(f"[{client_id}] ACK: {message.get('message')}")
        
        elif msg_type == 'status':
            data = message.get('data', {})
            print(f"[{client_id}] Status - Mode: {message.get('mode')}, Data: {data}")
        
        elif msg_type == 'telemetry':
            data = message.get('data', {})
            print(f"[{client_id}] Telemetry - Distance: {message.get('distance')}cm, Detections: {message.get('detections_count')}, FPS: {message.get('fps'):.2f}")
    
    def broadcast_message(self, message):
        """Send message to all connected clients"""
        json_msg = json.dumps(message)
        for client_socket in self.clients:
            try:
                client_socket.send(json_msg.encode('utf-8'))
            except Exception as e:
                print(f"Error broadcasting: {e}")
    
    def send_to_client(self, client_index, message):
        """Send message to specific client"""
        if client_index < len(self.clients):
            try:
                json_msg = json.dumps(message)
                self.clients[client_index].send(json_msg.encode('utf-8'))
                return True
            except Exception as e:
                print(f"Error sending to client: {e}")
        return False
    
    def interactive_mode(self):
        """Interactive command interface"""
        print("\n" + "=" * 70)
        print("ROBOT SERVER - INTERACTIVE MODE")
        print("=" * 70)
        print("\nCommands:")
        print("  list          - List connected clients")
        print("  mode <idx> <m> - Set client mode (auto/manual) - e.g. 'mode 0 manual'")
        print("  move <idx> <c> - Send movement command (F/B/L/R/S) - e.g. 'move 0 F'")
        print("  broadcast <m> - Broadcast message to all clients")
        print("  help          - Show this help")
        print("  quit          - Shutdown server\n")
        
        while self.running:
            try:
                cmd = input("server> ").strip().split()
                
                if not cmd:
                    continue
                
                action = cmd[0].lower()
                
                if action == 'list':
                    print(f"\nConnected clients: {len(self.clients)}")
                    for i, client in enumerate(self.clients):
                        mode = self.client_modes.get(client, 'unknown')
                        print(f"  [{i}] {client.getpeername()} - Mode: {mode}")
                    print()
                
                elif action == 'mode' and len(cmd) >= 3:
                    try:
                        client_idx = int(cmd[1])
                        new_mode = cmd[2].lower()
                        
                        if new_mode not in ['auto', 'manual']:
                            print("Mode must be 'auto' or 'manual'")
                            continue
                        
                        message = {'type': 'mode', 'mode': new_mode}
                        if self.send_to_client(client_idx, message):
                            self.client_modes[self.clients[client_idx]] = new_mode
                            print(f"Sent mode '{new_mode}' to client {client_idx}\n")
                    except ValueError:
                        print("Invalid client index\n")
                
                elif action == 'move' and len(cmd) >= 3:
                    try:
                        client_idx = int(cmd[1])
                        movement = cmd[2].upper()
                        
                        if movement not in ['F', 'B', 'L', 'R', 'S']:
                            print("Movement must be F/B/L/R/S")
                            continue
                        
                        message = {'type': 'movement', 'action': movement}
                        if self.send_to_client(client_idx, message):
                            print(f"Sent command '{movement}' to client {client_idx}\n")
                    except ValueError:
                        print("Invalid client index\n")
                
                elif action == 'broadcast' and len(cmd) >= 2:
                    mode = cmd[1].lower()
                    if mode in ['auto', 'manual']:
                        message = {'type': 'mode', 'mode': mode}
                        self.broadcast_message(message)
                        print(f"Broadcast mode '{mode}' to all clients\n")
                
                elif action == 'help':
                    print("\nCommands:")
                    print("  list          - List connected clients")
                    print("  mode <idx> <m> - Set client mode (auto/manual)")
                    print("  move <idx> <c> - Send movement command (F/B/L/R/S)")
                    print("  broadcast <m> - Broadcast message to all clients")
                    print("  help          - Show this help")
                    print("  quit          - Shutdown server\n")
                
                elif action == 'quit':
                    print("Shutting down server...")
                    self.shutdown()
                    break
                
                else:
                    print("Unknown command. Type 'help' for commands.\n")
            
            except KeyboardInterrupt:
                print("\nShutting down...")
                self.shutdown()
                break
            except Exception as e:
                print(f"Error: {e}\n")
    
    def shutdown(self):
        """Shutdown the server"""
        self.running = False
        
        # Close all client connections
        for client_socket in self.clients:
            try:
                client_socket.close()
            except:
                pass
        
        # Close server socket
        if self.server_socket:
            self.server_socket.close()
        
        print("✓ Server shutdown complete")


def main():
    parser_help = """
    Robot Control Server
    
    Usage:
      python robot_server.py [--host HOST] [--port PORT]
    
    Examples:
      python robot_server.py                    # Default: localhost:5000
      python robot_server.py --host 0.0.0.0   # Listen on all interfaces
      python robot_server.py --port 8000       # Use port 8000
    """
    
    print(parser_help)
    
    host = '0.0.0.0'  # Listen on all interfaces
    port = 5000
    
    if len(sys.argv) > 1:
        if '--host' in sys.argv:
            host = sys.argv[sys.argv.index('--host') + 1]
        if '--port' in sys.argv:
            port = int(sys.argv[sys.argv.index('--port') + 1])
    
    server = RobotServer(host=host, port=port)
    
    if server.start():
        server.interactive_mode()
    else:
        print("Failed to start server")


if __name__ == "__main__":
    main()