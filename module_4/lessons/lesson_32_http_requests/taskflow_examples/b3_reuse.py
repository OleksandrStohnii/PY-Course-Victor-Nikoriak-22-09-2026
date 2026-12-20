# Block 3 — reuse.py: 200 requests, 200 connections vs 1. Try with TASKFLOW_HANDSHAKE_DELAY=0.02 on the stub.
import time
import os
import requests

BASE = "http://127.0.0.1:8029"
HEADERS = {"Authorization": f"Bearer {os.environ['TASKFLOW_TOKEN']}"}

N = 200

def stats():
    return requests.get(f"{BASE}/lab/stats", timeout=5).json()

requests.post(f"{BASE}/lab/reset", timeout=5)
start = time.perf_counter()
for _ in range(N):
    requests.get(f"{BASE}/tasks/1", headers=HEADERS, timeout=5)
print(f"requests.get x{N}   : {time.perf_counter() - start:.2f}s  {stats()}")

requests.post(f"{BASE}/lab/reset", timeout=5)
start = time.perf_counter()
with requests.Session() as session:
    session.headers.update(HEADERS)
    for _ in range(N):
        session.get(f"{BASE}/tasks/1", timeout=5)
print(f"Session().get x{N}  : {time.perf_counter() - start:.2f}s  {stats()}")
