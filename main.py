import asyncio
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from generate import process_image
from health import get_real_memory

import uvicorn

MAX_RAM = 1024 * 1024 * 512

app = FastAPI()

_total_requests = 0
_running_requests = 0
_lock = asyncio.Lock()


@app.get("/health")
async def health():
    return {
        "memory": get_real_memory(),
        "requests": {
            "total": _total_requests,
            "running": _running_requests,
        }
    }


@app.get("/generate")
async def generate(w: int, h: int):
    global _total_requests, _running_requests

    if get_real_memory() > MAX_RAM:
        raise HTTPException(status_code=503, detail="Not enough memory to process request")

    async with _lock:
        _total_requests += 1
        _running_requests += 1

    async def stream():
        global _running_requests
        try:
            async for chunk in process_image(w, h):
                yield chunk
        finally:
            async with _lock:
                _running_requests -= 1

    return StreamingResponse(stream(), media_type="image/png")


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=3000)
