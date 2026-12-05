from fastapi import FastAPI
from fastapi.responses import Response
from fastapi.middleware.cors import CORSMiddleware
from app.config import PROJECT_NAME, VERSION
from app.api.routes import router
from app.database.database import engine, Base
from app.ml.model_loader import model_loader
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create database tables on startup (idempotent)
Base.metadata.create_all(bind=engine)

app = FastAPI(title=PROJECT_NAME, version=VERSION)

# CORS middleware to allow React frontend to communicate with backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict to specific frontend URL in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router)

@app.on_event("startup")
async def startup_event():
    logger.info("Starting up application...")
    try:
        model_loader.load()
        if model_loader.model:
            logger.info("ML Model loaded successfully.")
        else:
            logger.warning("ML Model not found. Run 'python train_model.py' to generate it.")
    except Exception as e:
        logger.error(f"Failed to initialize ML model: {e}")

@app.get("/")
async def root():
    return {"message": f"Welcome to {PROJECT_NAME} v{VERSION}", "docs": "/docs"}



@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    """
    Browser automatically requests favicon.ico when opening any website.
    We return a simple 1x1 transparent PNG to avoid 404 errors.
    This is a standard practice in web development.
    """
    # 1x1 transparent PNG (smallest valid image)
    transparent_png = (
        b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01'
        b'\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89'
        b'\x00\x00\x00\nIDATx\x9cc\x00\x01\x00\x00\x05\x00\x01'
        b'\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82'
    )
    return Response(content=transparent_png, media_type="image/png")