from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os
import logging
from datetime import datetime

from .database import init_db
from .routes import auth, interview

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="AI Interview System",
    description="AI-powered interview platform with RAG-enhanced evaluation",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = datetime.now()
    response = await call_next(request)
    duration = (datetime.now() - start_time).total_seconds()
    
    logger.info(
        f"{request.method} {request.url.path} "
        f"- Status: {response.status_code} "
        f"- Duration: {duration:.2f}s"
    )
    return response

# Include routers
app.include_router(auth.router)
app.include_router(interview.router)


@app.on_event("startup")
async def startup_event():
    """Initialize database and RAG engine on startup"""
    # Create database tables
    init_db()
    logger.info("✅ Database initialized")
    
    # Initialize RAG engine with default knowledge (optional)
    try:
        from .rag_engine import rag_engine
        rag_engine.initialize_default_knowledge()
        logger.info("✅ RAG engine initialized with default knowledge")
    except ImportError as e:
        logger.warning(f"⚠️  RAG engine not available (langchain/chromadb not installed): {e}")
        logger.info("   The system will work without RAG context enhancement")
    except Exception as e:
        logger.warning(f"⚠️  RAG initialization warning: {e}")
        logger.info("   The system will work without RAG context")


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "AI Interview System API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


# Serve frontend if it exists
frontend_path = os.path.join(os.path.dirname(__file__), "..", "..", "frontend")
if os.path.exists(frontend_path):
    app.mount("/static", StaticFiles(directory=frontend_path), name="static")
    
    @app.get("/app")
    async def serve_frontend():
        return FileResponse(os.path.join(frontend_path, "index.html"))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
