import socket, threading, datetime

TARGET = "127.0.0.1"
LOG_FILE = "scan.txt"

def scan(port):
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(1)
            res = s.connect_ex((TARGET, port))
            msg = f"Port {port}: {'OPEN' if res == 0 else 'CLOSED'}"
    except Exception as e:
        msg = f"Port {port}: ERROR ({e})"
    
    print(msg)
    with open(LOG_FILE, "a") as f:
        f.write(f"{datetime.datetime.now()} - {msg}\n")

with open(LOG_FILE, "w") as f:
    f.write(f"Scan on {TARGET}\n")

for p in range(1, 25):
    threading.Thread(target=scan, args=(p,)).start()
    if threading.active_count() > 10: # Limit concurrency
        [t.join() for t in threading.enumerate() if t != threading.main_thread()]