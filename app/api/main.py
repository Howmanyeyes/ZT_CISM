# app/api/main.py
import uvicorn, asyncio
from fastapi import FastAPI
from .routes import router
from ..api.deps import pub
app = FastAPI(title="Async Task Service", version="1.0.0")
app.include_router(router)

@app.on_event("startup")
async def _startup():
    await pub.init()

if __name__ == "__main__":
    uvicorn.run("app.api.main:app", host="0.0.0.0", port=8000)
