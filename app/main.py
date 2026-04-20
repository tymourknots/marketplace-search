from fastapi import FastAPI

from app.config import settings
from app.database import Base, engine
from app.middleware.rate_limit import RateLimitMiddleware
from app.routers import search_router

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.app_name,
    description="A backend service for merchant discovery with search and ranking",
    version="0.1.0",
)

# Add rate limiting middleware
app.add_middleware(
    RateLimitMiddleware,
    requests_per_window=settings.rate_limit_requests,
    window_seconds=settings.rate_limit_window_seconds,
)

# Include routers
app.include_router(search_router)


@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}
