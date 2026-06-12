import cv2
import threading
import time
import requests
import numpy as np
from collections import deque

class VisionNerve:
    def __init__(self, ip="192.168.4.1", port=9000):
        self.stream_url = f"http://{ip}:{port}/mjpg"
        self.latest_frame = None
        self.is_connected = False
        self.fps = 0
        self._running = False
        self._thread = None
        self._frame_times = deque(maxlen=30)

    def start(self):
        self._running = True
        self._thread = threading.Thread(target=self._capture_loop, daemon=True)
        self._thread.start()
        print("OPTICAL NERVE: High-Fidelity Tail-Drop Decoder Active.")

    def stop(self):
        self._running = False

    def _capture_loop(self):
        while self._running:
            try:
                # Use requests for better session/chunk handling
                resp = requests.get(self.stream_url, stream=True, timeout=3)
                if resp.status_code != 200:
                    time.sleep(1)
                    continue

                print("OPTICAL NERVE: Raw Stream Link Established. ⚡")
                buffer = bytearray()
                
                for chunk in resp.iter_content(chunk_size=4096):
                    if not self._running: break
                    buffer.extend(chunk)
                    
                    # Look for JPEG Start/End markers
                    a = buffer.find(b'\xff\xd8')
                    b = buffer.find(b'\xff\xd9')
                    
                    if a != -1 and b != -1:
                        # We found at least one frame.
                        # TAIL-DROP STRATEGY: Check if there's ANOTHER frame after this one.
                        # If so, this frame is already 'old'—discard it and skip to the next one.
                        next_a = buffer.find(b'\xff\xd8', b + 2)
                        if next_a != -1:
                            # Discard the old frame and start parsing from the next one
                            del buffer[:next_a]
                            continue

                        # This is the latest frame in the buffer
                        jpg = buffer[a:b+2]
                        del buffer[:b+2]
                        
                        # Blazing fast decode
                        frame = cv2.imdecode(np.frombuffer(jpg, dtype=np.uint8), cv2.IMREAD_COLOR)
                        if frame is not None:
                            self.is_connected = True
                            self.latest_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                            
                            # Telemetry
                            self._frame_times.append(time.time())
                            if len(self._frame_times) > 1:
                                dt = self._frame_times[-1] - self._frame_times[0]
                                self.fps = int(len(self._frame_times) / dt) if dt > 0 else 0
                                
            except Exception:
                self.is_connected = False
                self.fps = 0
                time.sleep(1)

    def get_frame(self):
        return self.latest_frame

