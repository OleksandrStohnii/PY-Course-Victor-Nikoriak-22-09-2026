# Block 4 — async_all.py: AsyncClient + gather — the same waiting, overlapped
import asyncio
import os
import time
import httpx

BASE = "http://127.0.0.1:8029"
HEADERS = {"Authorization": f"Bearer {os.environ['TASKFLOW_TOKEN']}"}


async def main():
    start = time.perf_counter()
    async with httpx.AsyncClient(base_url=BASE, headers=HEADERS, timeout=10) as client:
        async def one(project_id):
            response = await client.get(f"/projects/{project_id}/tasks")
            response.raise_for_status()
            return response.json()["count"]

        counts = await asyncio.gather(*(one(p) for p in range(1, 21)))
    print(f"async {len(counts)} projects in {time.perf_counter() - start:.2f}s")

asyncio.run(main())
