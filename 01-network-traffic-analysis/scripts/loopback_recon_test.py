"""Generate a small, controlled TCP connection sequence on localhost only."""
import socket
import time

for port in range(8100, 8106):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(1)
        result = s.connect_ex(("127.0.0.1", port))
        status = "Open" if result == 0 else f"Connection failed ({result})"
        print(f"Port {port}: {status}")
    time.sleep(0.1)
