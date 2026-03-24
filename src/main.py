"""
Regulatory Flight Simulator - Main Application Entry Point
模拟卫健委飞行检查官，生成检查问题，帮医院主动发现监管风险
"""

import os
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse

from . import routes

# Load environment variables
from dotenv import load_dotenv

load_dotenv()

# Create FastAPI app
app = FastAPI(
    title="Regulatory Flight Simulator",
    description="模拟卫健委飞行检查官，生成检查问题，帮医院主动发现监管风险",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routes
app.include_router(routes.inspection.router)

# Mount static files for frontend
app.mount(
    "/static",
    StaticFiles(directory=Path(__file__).parent.parent / "frontend"),
    name="static",
)


@app.get("/")
async def root():
    """Root endpoint - serve the Web UI."""
    frontend_path = Path(__file__).parent.parent / "frontend" / "index.html"
    if frontend_path.exists():
        with open(frontend_path, "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    return {"message": "Regulatory Flight Simulator API"}


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "regulatory-flight-simulator"}


if __name__ == "__main__":
    import uvicorn

    host = os.getenv("APP_HOST", "0.0.0.0")
    port = int(os.getenv("APP_PORT", 8000))

    uvicorn.run(app, host=host, port=port, reload=True)
