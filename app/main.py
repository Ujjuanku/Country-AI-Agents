import os
import uvicorn
import logging
from fastapi import FastAPI
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from dotenv import load_dotenv

import app.utils.logger as app_logger

# Load environment variables
load_dotenv()

# Setup root logger
app_logger.setup_logger()
logger = logging.getLogger("app.main")

from app.api.routes import router as api_router
from app.api.routes import limiter

def create_app() -> FastAPI:
    app = FastAPI(
        title="Country Information AI Agent",
        description="A production-quality AI agent that answers questions about countries.",
        version="1.0.0"
    )
    
    # Configure Rate Limiter
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
    
    # Add routers
    app.include_router(api_router)
    
    @app.on_event("startup")
    async def startup_event():
        if not os.getenv("OPENAI_API_KEY"):
            logger.warning("OPENAI_API_KEY environment variable is missing! The agent will fail calling LLM nodes.")
        logger.info("Application starting up...")
        
    return app

app = create_app()

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
