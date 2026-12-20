# Block 4 — aio_all.py: the same on aiohttp (to read other people's code)
import asyncio
import os
import time
import aiohttp

BASE = "http://127.0.0.1:8029"
HEADERS = {"Authorization": f"Bearer {os.environ['TASKFLOW_TOKEN']}"}


async def main():
    start = time.perf_counter()
    timeout = aiohttp.ClientTimeout(total=10)
    async with aiohttp.ClientSession(BASE, headers=HEADERS, timeout=timeout) as session:
        async def one(project_id):
            async with session.get(f"/projects/{project_id}/tasks") as response:
                response.raise_for_status()
                payload = await response.json()
                return payload["count"]

        counts = await asyncio.gather(*(one(p) for p in range(1, 21)))
    print(f"aiohttp {len(counts)} projects in {time.perf_counter() - start:.2f}s")

asyncio.run(main())
