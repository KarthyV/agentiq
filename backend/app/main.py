from fastapi import FastAPI
from app.core.config import settings
from fastapi.middleware.cors import CORSMiddleware
from app.core.db import Base, engine
from app.core.db import SessionLocal
from app.models import User
from app.routes import auth_router, research_router
from app.middleware import HTTPLoggingMiddleware
from app.core.logger import configure_uvicorn_logging, logger
import logging


app = FastAPI(
    title="AgentIQ",
    description="An AI agent that can perform various tasks based on user input.",
    version="1.0.0",
    debug=settings.debug
)

# Add HTTP logging middleware (optional - comment out if too verbose)
# app.add_middleware(HTTPLoggingMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.api_cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(
    auth_router
)

app.include_router(
    research_router
)

@app.get('/health')
async def health_check():
    return {"status": "ok", "environment": settings.environment, "service": "agentiq-backend" }

@app.get('/')
async def root():
    return {"message": "Welcome to AgentIQ! Visit /docs for API documentation."}

@app.on_event("startup")
def startup():
    # Configure logging
    configure_uvicorn_logging()
    logger.info("=" * 80)
    logger.info(f"AgentIQ Backend Starting | Environment: {settings.environment}")
    logger.info("=" * 80)
    
    # Create database tables
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created/verified")

@app.get('/test-db')
async def test_db_connection():
    db = SessionLocal()   
    try:
        users = db.query(User).all()
        return {"status": "ok", "message": "Database connection successful", "users_count": len(users)} 
    except Exception as e:
        return { 'status': 'error', 'message': str(e) }
    finally:
        db.close()