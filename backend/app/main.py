from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging

#router
from app.routers import chat

# debug logs toh
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# fast api connection
app = FastAPI(title="Agri-Aid API", version="3.1")

# middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(chat.router)

@app.get("/")
async def root():
    return {
        "message": "Agri-Aid API v3.1",
        "status": "running",
        "endpoints": {
            "chat": "/api/v1/chat",
            "health": "/health"
        }
    }

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "agri-aid"}

@app.on_event("startup")
async def startup_event():
    logger.info("Agri-Aid API starting up...")
    logger.info(" FastAPI application ready")

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Agri-Aid API shutting down...")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )
