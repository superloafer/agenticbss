"""
Agentic BSS v0.3 -- FastAPI Backend Entry Point
Network-Aware Agentic BSS Platform for Global Telecom Operators
Multi-View / eTOM-Aligned / Tiered Autonomy
"""

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from backend.database import init_db, seed_demo_data
from backend.routers import chat, offers, anomalies, strategies, workflow, agents
from backend.routers import customers, cases, orders


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    seed_demo_data()
    print("[AgenticBSS v0.3] Database initialized. Demo data seeded.")
    print("[AgenticBSS v0.3] 7 specialist agents ready. 5 E2E BPM workflows loaded.")
    print("[AgenticBSS v0.3] Multi-view platform online.")
    yield
    print("[AgenticBSS v0.3] Shutting down.")


app = FastAPI(
    title="Agentic BSS Platform",
    description="Network-Aware Agentic BSS Platform for Global Telecom Operators -- Multi-View / eTOM-Aligned",
    version="0.3.0-alpha",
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
    return {"status": "ok", "service": "AgenticBSS", "version": "0.3.0-alpha", "views": ["care", "studio", "ops", "product", "guardian"]}

# API routers
app.include_router(chat.router)
app.include_router(offers.router)
app.include_router(anomalies.router)
app.include_router(strategies.router)
app.include_router(workflow.router)
app.include_router(agents.router)
app.include_router(customers.router)
app.include_router(cases.router)
app.include_router(orders.router)

# Static frontend -- mounted LAST so API routes take priority
import os
frontend_path = os.path.join(os.path.dirname(__file__), "..", "frontend")
if os.path.isdir(frontend_path):
    app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")
