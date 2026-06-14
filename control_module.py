import socket
import threading
import time

class MotorCortex:
    def __init__(self, ip="127.0.0.1", port=5005):
        self.target = (ip, port)
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.is_connected = True # Always connected locally
        self._running = False
        
        # Local state cache for telemetry display only
        self.state = { "I": "IDLE" }

    def start(self):
        self._running = True
        print("MOTOR CORTEX: Spark of Zeus Bridge Active.")

    def stop(self):
        self._running = False
        self.trigger_stop()

    def send_action(self, action):
        """Send a string command through the C++ bridge."""
        self.state["I"] = action
        self.sock.sendto(action.encode(), self.target)

    def set_joystick(self, x, y):
        """Send a pure vector through the C++ bridge."""
        self.state["I"] = "vector"
        payload = f"joy:{x},{y}"
        self.sock.sendto(payload.encode(), self.target)

    def trigger_stop(self):
        self.state["I"] = "stop"
        self.sock.sendto(b"stop", self.target)

    def toggle_flag(self, flag):
        """Pass toggle flags through the bridge."""
        payload = f"toggle:{flag}"
        self.sock.sendto(payload.encode(), self.target)
        return True # Optimistic toggle
