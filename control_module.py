import asyncio
import websockets
import threading
import json

class MotorCortex:
    def __init__(self, ip="192.168.4.1", port=8765):
        self.ws_url = f"ws://{ip}:{port}"
        self.is_connected = False
        self._running = False
        self._thread = None
        
        # Official JSON State Mapping
        self.state = {
            "N": False, "O": False, "P": False, "M": False, "J": False,
            "E": False, "F": False, "G": True, "I": "", "K": [0, 0]
        }

    def start(self):
        self._running = True
        self._thread = threading.Thread(target=self._start_loop, daemon=True)
        self._thread.start()
        print("MOTOR CORTEX: Initialized (JSON Protocol).")

    def stop(self):
        self._running = False
        self.set_velocity(0, 0)
        self.state["F"] = True
        if self._thread:
            self._thread.join(timeout=1.0)

    def send_action(self, action):
        """Send a specific text command (Region I) with the correct directional vector."""
        self.state["I"] = action
        
        # Match the vector mathematically to the requested action
        if action == "forward":
             self.state["K"] = [0, 100]
        elif action == "backward":
             self.state["K"] = [0, -100]
        elif action == "move left":
             self.state["K"] = [-100, 0]
        elif action == "move right":
             self.state["K"] = [100, 0]
        elif action == "turn left":
             # Turning in place (pure rotation)
             self.state["K"] = [0, 0] 
        elif action == "turn right":
             self.state["K"] = [0, 0]
        else:
             self.state["K"] = [0, 0]

    def set_joystick(self, x, y):
        """Send a pure vector command (Region K)."""
        self.state["I"] = ""
        self.state["K"] = [int(x), int(y)]

    def toggle_flag(self, flag):
        """Toggle boolean states like Drift (J) or Lamp (C)."""
        if flag in self.state:
            self.state[flag] = not self.state[flag]
            return self.state[flag]
        return False

    def trigger_stop(self):
        self.state["I"] = "stop"
        self.state["K"] = [0, 0]
        self.state["F"] = True

    def _start_loop(self):
        asyncio.run(self._ws_loop())

    async def _ws_loop(self):
        while self._running:
            try:
                async with websockets.connect(self.ws_url, open_timeout=1) as ws:
                    self.is_connected = True
                    print("MOTOR CORTEX: Hardware Handshake Successful ⚡")
                    
                    # ONE-TIME PULSE: Reset hardware state
                    self.state["G"] = True
                    await ws.send(json.dumps(self.state))
                    await asyncio.sleep(0.1)
                    self.state["G"] = False # Toggle off immediately
                    
                    while self._running:
                        # Construct payload
                        payload = json.dumps(self.state)
                        await ws.send(payload)
                        
                        # Auto-clear momentary stop pulses
                        if self.state["F"]: self.state["F"] = False
                            
                        # 10Hz Heartbeat (100ms)
                        # Slower rate ensures ESP32 can parse JSON without lagging video
                        await asyncio.sleep(0.1) 
            except Exception:
                self.is_connected = False
                await asyncio.sleep(1)
