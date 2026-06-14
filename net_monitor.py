import urllib.request
import time
import subprocess
import datetime

CAR_IP = "192.168.4.1"
STREAM_URL = f"http://{CAR_IP}:9000/mjpg"
LOG_FILE = "telemetry.log"

def log(msg):
    timestamp = datetime.datetime.now().strftime("%H:%M:%S.%f")[:-3]
    entry = f"[{timestamp}] {msg}"
    print(entry)
    with open(LOG_FILE, "a") as f:
        f.write(entry + "\n")

def check_wifi():
    """Returns True if Spark_of_Zeus is the active SSID"""
    try:
        result = subprocess.run(["nmcli", "-t", "-f", "active,ssid", "dev", "wifi"], capture_output=True, text=True)
        for line in result.stdout.split('\n'):
            if line.startswith('yes:'):
                return line.split(':')[1] == 'Spark_of_Zeus'
    except Exception:
        pass
    return False

def ping_car():
    """Returns latency in ms, or -1 if unreachable"""
    try:
        result = subprocess.run(["ping", "-c", "1", "-W", "1", CAR_IP], capture_output=True, text=True)
        if result.returncode == 0:
            # Extract time=XX.X ms
            time_str = result.stdout.split("time=")[1].split(" ")[0]
            return float(time_str)
    except Exception:
        pass
    return -1

def test_stream():
    """Attempts to connect to stream and download a single chunk. Returns True if successful."""
    try:
        start_time = time.time()
        req = urllib.request.urlopen(STREAM_URL, timeout=1.0)
        chunk = req.read(1024)
        req.close()
        if len(chunk) > 0:
            return True, (time.time() - start_time) * 1000
    except Exception as e:
        return False, str(e)
    return False, "Empty Chunk"

def run_diagnostic():
    log("=== STARTING ZEUS NETWORK DIAGNOSTIC ===")
    
    # 1. Baseline Wi-Fi Check
    if not check_wifi():
        log("CRITICAL ERROR: OS is NOT connected to Zeus_Car Wi-Fi.")
        return

    log("Wi-Fi SSID Verified: Zeus_Car")
    
    consecutive_ping_fails = 0
    consecutive_stream_fails = 0
    samples = 100
    
    log(f"Sampling {samples} iterations (~20 seconds)...")
    
    for i in range(samples):
        # Ping Test
        latency = ping_car()
        if latency != -1:
            log(f"[Ping] OK: {latency:.1f}ms")
            consecutive_ping_fails = 0
        else:
            consecutive_ping_fails += 1
            log(f"[Ping] FAIL (Sequence {consecutive_ping_fails})")
            
        # Stream Test
        stream_ok, stream_info = test_stream()
        if stream_ok:
            log(f"[Stream] OK: Data fetched in {stream_info:.1f}ms")
            consecutive_stream_fails = 0
        else:
            consecutive_stream_fails += 1
            log(f"[Stream] FAIL: {stream_info} (Sequence {consecutive_stream_fails})")
            
        # Analysis triggers
        if consecutive_ping_fails > 3:
            log("DIAGNOSTIC EVENT: Severe ICMP Packet Loss. The ESP32 Wi-Fi radio is dropping packets or restarting.")
        if consecutive_stream_fails > 3 and consecutive_ping_fails == 0:
            log("DIAGNOSTIC EVENT: Pings OK, but Stream Failed. The ESP32 is thermally throttled or the HTTP server crashed.")
            
        time.sleep(0.2)

    log("=== DIAGNOSTIC COMPLETE ===")

if __name__ == "__main__":
    run_diagnostic()
