import logging
import json
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from prometheus_client import Counter, Histogram, generate_latest, REGISTRY
from app.core.config import settings
from app.db.database import Base, engine
from app.api.v1 import api_router
from sqlalchemy import text

logger = logging.getLogger(__name__)

# Prometheus metrics
request_count = Counter(
    'http_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status_code']
)

request_duration = Histogram(
    'http_request_duration_seconds',
    'HTTP request duration in seconds',
    ['method', 'endpoint']
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifecycle management."""
    # Startup
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    Base.metadata.create_all(bind=engine)
    yield
    # Shutdown
    logger.info("Shutting down application")

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="BookStore REST API with FastAPI and PostgreSQL",
    lifespan=lifespan
)

# Middleware for metrics
@app.middleware("http")
async def add_metrics(request: Request, call_next):
    """Record request metrics."""
    with request_duration.labels(
        method=request.method,
        endpoint=request.url.path
    ).time():
        response = await call_next(request)
        request_count.labels(
            method=request.method,
            endpoint=request.url.path,
            status_code=response.status_code
        ).inc()
        return response

@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log HTTP requests in JSON format."""
    response = await call_next(request)
    logger.info(json.dumps({
        "method": request.method,
        "path": request.url.path,
        "status_code": response.status_code,
        "client_host": request.client.host if request.client else None,
    }))
    return response

# Health check endpoint
@app.get("/health/live", tags=["health"])
async def liveness_probe():
    """Liveness probe for Kubernetes."""
    return {"status": "alive", "app": settings.APP_NAME}

@app.get("/health/ready", tags=["health"])
async def readiness_probe():
    """Readiness probe for Kubernetes."""
    try:
        from app.db.database import SessionLocal
        db = SessionLocal()
        db.execute(text("SELECT 1"))
        db.close()
        return {"status": "ready", "database": "connected"}
    except Exception as e:
        logger.error(f"Readiness check failed: {e}")
        return JSONResponse(
            status_code=503,
            content={"status": "not ready", "error": str(e)}
        )

# Metrics endpoint
@app.get("/metrics", tags=["metrics"])
async def metrics():
    """Prometheus metrics endpoint."""
    return generate_latest(REGISTRY).decode("utf-8")

# Include API router
app.include_router(api_router)

@app.get("/", tags=["root"])
async def root():
    """Root endpoint."""
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "health": "/health/live"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )
