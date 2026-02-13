"""
Application factory — creates and configures the FastAPI instance.

Responsibilities:
  1. Mount CORS middleware (so the React dev server can call us)
  2. Register the image router
  3. Provide a health-check endpoint at GET /api/health
  4. In production, serve the built React frontend as static files
"""

import logging
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

# ── Logging ──────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(name)s  %(message)s",
    datefmt="%H:%M:%S",
)

from app.config import settings
from app.routes.images import router as images_router

# Path to the built frontend (copied here by the deploy script).
STATIC_DIR = Path(__file__).resolve().parent.parent / "static"


def create_app() -> FastAPI:
    """Build and return the configured FastAPI application."""

    app = FastAPI(
        title="Image Transformation Service",
        description=(
            "Upload an image → remove its background (remove.bg API) "
            "→ flip it horizontally → host it on ImgBB."
        ),
        version="1.0.0",
    )

    # ── CORS ─────────────────────────────────────────────────────────────
    # In production the frontend is served from the same origin,
    # so CORS is not strictly needed — but we keep it as a safety net.
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ── API routers ──────────────────────────────────────────────────────
    app.include_router(images_router)

    # ── Health check ─────────────────────────────────────────────────────
    @app.get("/api/health", tags=["System"])
    async def health_check():
        return {"status": "ok"}

    # ── Serve React frontend (production only) ───────────────────────────
    if STATIC_DIR.is_dir():
        # Serve JS/CSS/images/etc. from /assets
        app.mount(
            "/assets",
            StaticFiles(directory=STATIC_DIR / "assets"),
            name="static-assets",
        )

        # Serve any other static files at root level (favicon, etc.)
        @app.get("/favicon.svg")
        async def favicon():
            return FileResponse(STATIC_DIR / "favicon.svg")

        # Catch-all: serve index.html for any non-API route (SPA routing)
        @app.get("/{full_path:path}")
        async def serve_spa(request: Request, full_path: str):
            # Don't intercept /api or /docs routes
            if full_path.startswith("api") or full_path.startswith("docs") or full_path.startswith("openapi"):
                return
            file_path = STATIC_DIR / full_path
            if file_path.is_file():
                return FileResponse(file_path)
            return FileResponse(STATIC_DIR / "index.html")

    return app


app = create_app()
