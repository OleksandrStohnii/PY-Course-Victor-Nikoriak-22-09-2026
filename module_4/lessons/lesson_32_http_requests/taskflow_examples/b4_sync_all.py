# Block 4 — sync_all.py: 20 projects one after another (~0.2 s each)
import os
import time
import httpx

BASE = "http://127.0.0.1:8029"
HEADERS = {"Authorization": f"Bearer {os.environ['TASKFLOW_TOKEN']}"}

start = time.perf_counter()
with httpx.Client(base_url=BASE, headers=HEADERS, timeout=10) as client:
    for project_id in range(1, 21):
        response = client.get(f"/projects/{project_id}/tasks")
        response.raise_for_status()
print(f"sync  20 projects in {time.perf_counter() - start:.2f}s")
