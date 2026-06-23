"""FastAPI application entrypoint."""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api import analysis, creatives, files, health, projects, results, review
from app.core.config import get_settings
from app.core.exceptions import AppError

settings = get_settings()

app = FastAPI(
    title="Compliance Legal Preflight API",
    version="0.1.0",
    description=(
        "Preflight / pre-check API for advertising creatives. "
        "MVP runs a mock analysis pipeline — it does not provide legal advice "
        "and does not replace review by a qualified lawyer."
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(AppError)
async def app_error_handler(_: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.message})


app.include_router(health.router)
app.include_router(projects.router)
app.include_router(creatives.router)
app.include_router(files.router)
app.include_router(analysis.router)
app.include_router(results.router)
app.include_router(review.router)


@app.get("/", tags=["health"])
def root() -> dict:
    return {
        "service": "compliance-legal-preflight",
        "status": "ok",
        "docs": "/docs",
    }
