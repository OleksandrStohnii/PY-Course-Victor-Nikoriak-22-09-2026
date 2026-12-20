# Block 2 — hang.py after the fix: two seconds and a clear exception instead of silence
import time
import requests

start = time.perf_counter()
try:
    requests.get("http://127.0.0.1:8029/lab/hang", timeout=2)
except requests.exceptions.ReadTimeout as exc:
    print(f"{type(exc).__name__} after {time.perf_counter() - start:.2f}s")
    print(exc)
