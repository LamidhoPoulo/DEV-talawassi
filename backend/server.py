from fastapi import FastAPI, APIRouter
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging
from pathlib import Path
from dotenv import load_dotenv
import os

# Import database and routers
from .database import database
from .routers import auth, videos, categories, channels, user, search

# Load environment variables
ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Application lifespan management
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting up Talawassi API...")
    await database.connect_to_mongo()
    logger.info("Database connected successfully")
    yield
    # Shutdown
    logger.info("Shutting down Talawassi API...")
    await database.close_mongo_connection()
    logger.info("Database connection closed")

# Create the main app
app = FastAPI(
    title="Talawassi API",
    description="API for the Talawassi educational video platform",
    version="1.0.0",
    lifespan=lifespan
)

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Root endpoint
@api_router.get("/")
async def root():
    return {"message": "Talawassi API v1.0 - Educational Video Platform"}

@api_router.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "Talawassi API",
        "version": "1.0.0"
    }

# Include all routers
api_router.include_router(auth.router)
api_router.include_router(videos.router)
api_router.include_router(categories.router)
api_router.include_router(channels.router)
api_router.include_router(user.router)
api_router.include_router(search.router)

# Include the main API router
app.include_router(api_router)

# Error handlers
@app.exception_handler(404)
async def not_found_handler(request, exc):
    return {"error": "Endpoint not found", "status_code": 404}

@app.exception_handler(500)
async def internal_error_handler(request, exc):
    logger.error(f"Internal server error: {exc}")
    return {"error": "Internal server error", "status_code": 500}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "server:app", 
        host="0.0.0.0", 
        port=8001, 
        reload=True,
        log_level="info"
    )