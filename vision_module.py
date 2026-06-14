import cv2
import time
import requests
import numpy as np
from multiprocessing import Process, Queue, Event, Value
from collections import deque

class VisionNerve:
    def __init__(self, ip="192.168.4.1", port=9000):
        self.stream_url = f"http://{ip}:{port}/mjpg"
        self._frame_queue = Queue(maxsize=1) # STRICT TAIL-DROP: only ever 1 frame
        self._is_connected = Value('b', False)
        self._fps = Value('i', 0)
        self._stop_event = Event()
        self._process = None

    def start(self):
        self._stop_event.clear()
        self._process = Process(target=self._capture_worker, args=(self.stream_url, self._frame_queue, self._is_connected, self._fps, self._stop_event), daemon=True)
        self._process.start()
        print("OPTICAL NERVE: High-Fidelity Multi-Core Decoder Active.")

    def stop(self):
        self._stop_event.set()
        if self._process:
            self._process.terminate()
            self._process.join()

    @property
    def is_connected(self):
        return self._is_connected.value

    @property
    def fps(self):
        return self._fps.value

    def get_frame(self):
        # FRAME PERSISTENCE: Always return the last good frame even if is_connected is False
        # this prevents the 'flashing' to black during minor network hiccups.
        try:
            # Try to get the absolute newest frame
            frame = self._frame_queue.get_nowait()
            self._last_good_frame = frame
            return frame
        except:
            # If queue is empty, return the previous valid frame instead of None
            return getattr(self, '_last_good_frame', None)

    def _capture_worker(self, url, queue, connected_val, fps_val, stop_event):
        import cv2
        frame_times = deque(maxlen=30)
        while not stop_event.is_set():
            try:
                # Use FFMPEG backend for highest performance on ARM
                cap = cv2.VideoCapture(url, cv2.CAP_FFMPEG)
                # CRITICAL: Force buffer to 1 to drop all old frames
                cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
                
                if not cap.isOpened():
                    connected_val.value = False
                    time.sleep(1)
                    continue

                while not stop_event.is_set():
                    ret, frame = cap.read()
                    if not ret:
                        break
                    
                    connected_val.value = True
                    # OpenCV uses BGR, PyGame expects RGB
                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    
                    # Force single-frame latency in the queue
                    if not queue.empty():
                        try: queue.get_nowait()
                        except: pass
                    queue.put(frame_rgb)
                    
                    # Telemetry calculation
                    frame_times.append(time.time())
                    if len(frame_times) > 1:
                        dt = frame_times[-1] - frame_times[0]
                        fps_val.value = int(len(frame_times) / dt) if dt > 0 else 0
                
                cap.release()
            except Exception:
                connected_val.value = False
                fps_val.value = 0
                time.sleep(1)
