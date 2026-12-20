# Block 2 — hang.py: no timeout means waiting for ever. Ctrl+C (Windows: Ctrl+Break) to stop.
import time
import requests

start = time.perf_counter()
print("calling requests.get with no timeout ...", flush=True)
requests.get("http://127.0.0.1:8029/lab/hang")
print(f"returned after {time.perf_counter() - start:.2f}s")
