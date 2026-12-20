# Block 4 — bounded.py: gather behind Semaphore(5) — slower on purpose, so nobody bans us
import asyncio
import os
import time
import httpx

BASE = "http://127.0.0.1:8029"
HEADERS = {"Authorization": f"Bearer {os.environ['TASKFLOW_TOKEN']}"}
LIMIT = 5


async def main():
    semaphore = asyncio.Semaphore(LIMIT)
    start = time.perf_counter()
    async with httpx.AsyncClient(base_url=BASE, headers=HEADERS, timeout=10) as client:
        async def one(project_id):
            async with semaphore:
                response = await client.get(f"/projects/{project_id}/tasks")
            response.raise_for_status()
            return response.json()["count"]

        counts = await asyncio.gather(*(one(p) for p in range(1, 21)))
    print(f"async {len(counts)} projects, limit {LIMIT}, in {time.perf_counter() - start:.2f}s")

asyncio.run(main())
