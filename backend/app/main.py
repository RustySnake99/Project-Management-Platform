import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.api import authentication, projects, tasks, dashboard
from app.core.exceptions import register_exception_handlers

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s => %(message)s")

app = FastAPI(title=settings.app_name)
app.add_middleware(CORSMiddleware, allow_origins=[i.strip() for i in settings.cors_origins.split(",")], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
register_exception_handlers(app)

app.include_router(authentication.router, prefix="/api/v1")
app.include_router(projects.router, prefix="/api/v1")
app.include_router(tasks.router, prefix="/api/v1")
app.include_router(dashboard.router, prefix="/api/v1")

@app.get("/status")
def status():
    return {"status": "ok"}
@app.get("/health")
def health():
    return {"status": "ok"}