"""
Agentic BSS -- FastAPI Backend Entry Point
Network-Aware Agentic BSS Platform Simulation
"""

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from backend.database import init_db
from backend.routers import chat, offers, anomalies, strategies, workflow, agents


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    print("[AgenticBSS] Database initialized. BPM engine loaded. 4 agents ready.")
    yield
    print("[AgenticBSS] Shutting down.")


app = FastAPI(
    title="Agentic BSS Platform",
    description="Network-Aware Agentic BSS Platform for Global Telecom Operators",
    version="0.2.0-alpha",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health check (must be before static files)
@app.get("/health")
async def health():
    return {"status": "ok", "service": "AgenticBSS", "version": "0.2.0-alpha"}

# API routers
app.include_router(chat.router)
app.include_router(offers.router)
app.include_router(anomalies.router)
app.include_router(strategies.router)
app.include_router(workflow.router)
app.include_router(agents.router)

# Static frontend -- mounted LAST so API routes take priority
import os
frontend_path = os.path.join(os.path.dirname(__file__), "..", "frontend")
if os.path.isdir(frontend_path):
    app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")
