# Block 1 — html_error.py: .json() on an HTML 500 fails with JSONDecodeError
import requests

response = requests.get("http://127.0.0.1:8029/lab/html-error", timeout=5)
print(response.status_code, response.headers["Content-Type"])
print(response.text[:60])
print(response.json())
