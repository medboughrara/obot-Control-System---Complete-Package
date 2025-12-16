"""
Robot Controller Module
Handles serial communication with Arduino for motor control
"""
import serial
import time
import threading

class RobotController:
    def __init__(self, serial_port='COM6', baud_rate=9600):
        """Initialize the robot controller with serial connection to Arduino"""        
        self.serial_port = serial_port
        self.baud_rate = baud_rate        
        try:
            self.serial_conn = serial.Serial(serial_port, baud_rate, timeout=1)
            time.sleep(0.01)  # Wait for Arduino to reset
            print(f"✓ Connected to Arduino on {serial_port}")
            self.distance = float('inf')  # Initialize distance to infinity
            # Start a thread to read distance data
            self.running = True
            self.read_thread = threading.Thread(target=self._read_distance, daemon=True)
            self.read_thread.start()
        except Exception as e:
            print(f"✗ Error connecting to Arduino: {e}")
            print("If you're on Windows, try using 'COM6' (or another COM port)")
            print("If you're on Linux, try using '/dev/ttyACM0' or '/dev/ttyUSB0'")
            raise
            
    def _read_distance(self):
        """Background thread to read distance data from Arduino"""
        while self.running:
            try:
                if self.serial_conn and self.serial_conn.is_open:
                    if self.serial_conn.in_waiting > 0:
                        try:
                            line = self.serial_conn.readline().decode().strip()
                            if line and line.startswith('D:'):  # Distance data
                                try:
                                    self.distance = float(line[2:])
                                except ValueError:
                                    pass  # Ignore invalid distance values
                        except UnicodeDecodeError:
                            pass  # Skip lines that can't be decoded
                else:
                    time.sleep(0.5)
            except Exception as e:
                # Suppress repeated error messages
                if not hasattr(self, '_last_error_msg') or str(e) != self._last_error_msg:
                    self._last_error_msg = str(e)
                time.sleep(0.5)
                
    def get_distance(self):
        """Get the last measured distance from the ultrasonic sensor"""
        return self.distance

    def send_command(self, command):
        """Send a command to the Arduino"""
        try:
            if self.serial_conn and self.serial_conn.is_open:
                self.serial_conn.write(command.encode())
                time.sleep(0.05)  # Reduced delay for faster response
        except Exception as e:
            print(f"Error sending command: {e}")
            # Try to reconnect
            try:
                self.serial_conn.close()
                time.sleep(1)
                self.serial_conn = serial.Serial(self.serial_port, self.baud_rate, timeout=1)
                self.serial_conn.write(command.encode())
                print("Reconnected to Arduino")
            except Exception as e2:
                print(f"Failed to reconnect: {e2}")

    def execute_timed_command(self, command, duration=2.0):
        """Execute a command for a specific duration then stop"""
        self.send_command(command + "\n")
        time.sleep(duration)  # Wait for specified duration
        self.send_command("S\n")  # Stop after duration
        time.sleep(0.1)  # Small delay after stop

    def move_forward(self, duration=2.0):
        """Move forward for specified duration"""
        self.execute_timed_command("F", duration)

    def move_backward(self, duration=2.0):
        """Move backward for specified duration"""
        self.execute_timed_command("B", duration)

    def turn_left(self, duration=2.0):
        """Turn left for specified duration"""
        self.execute_timed_command("L", duration)

    def turn_right(self, duration=2.0):
        """Turn right for specified duration"""
        self.execute_timed_command("R", duration)

    def stop(self):
        """Immediate stop"""
        self.send_command("S\n")
    
    def execute_command(self, cmd, duration=2.0):
        """Execute any command (F, B, L, R, S)"""
        if cmd == 'F':
            self.move_forward(duration)
        elif cmd == 'B':
            self.move_backward(duration)
        elif cmd == 'L':
            self.turn_left(duration)
        elif cmd == 'R':
            self.turn_right(duration)
        elif cmd == 'S':
            self.stop()
        else:
            print(f"Unknown command: {cmd}")

    def close(self):
        """Close serial connection"""
        self.running = False
        if self.serial_conn:
            self.serial_conn.close()
            print("Serial connection closed")


if __name__ == "__main__":
    # Test the robot controller
    import sys
    
    port = sys.argv[1] if len(sys.argv) > 1 else 'COM6'
    
    try:
        robot = RobotController(serial_port=port)
        print("Robot controller initialized successfully")
        print(f"Current distance: {robot.get_distance()} cm")
        robot.close()
    except Exception as e:
        print(f"Error: {e}")
