from fastapi import FastAPI

from src.api.tickets import router as tickets_router


app = FastAPI(title="AI-Tracer")

app.include_router(tickets_router, prefix="/api")


@app.get("/api/health")
async def health():
    return {"status": "ok"}