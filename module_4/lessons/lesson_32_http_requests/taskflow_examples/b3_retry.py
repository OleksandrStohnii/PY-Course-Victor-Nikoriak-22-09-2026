# Block 3 — retry.py: retries only for idempotent requests, with backoff; Retry-After is respected
import time
import requests
from requests.adapters import HTTPAdapter
from urllib3.util import Retry

BASE = "http://127.0.0.1:8029"

print(sorted(Retry.DEFAULT_ALLOWED_METHODS))      # no POST, no PATCH

retry = Retry(
    total=3,
    backoff_factor=0.5,                     # pauses: none, then 1s, then 2s
    status_forcelist=(429, 500, 502, 503, 504),
)
requests.post(f"{BASE}/lab/reset", timeout=5)
start = time.perf_counter()
with requests.Session() as session:
    session.mount("http://", HTTPAdapter(max_retries=retry))
    response = session.get(f"{BASE}/lab/flaky", timeout=5)
print(response.status_code, response.json(), f"in {time.perf_counter() - start:.2f}s")
