import logging
from fastapi import APIRouter, Request, HTTPException
from slowapi import Limiter
from slowapi.util import get_remote_address
from app.models.schemas import AskRequest, AskResponse
from app.services.country_service import process_question

logger = logging.getLogger("app.api")

router = APIRouter()
limiter = Limiter(key_func=get_remote_address)

@router.post("/ask", response_model=AskResponse)
@limiter.limit("10/minute")
async def ask_country_info(request: Request, ask_request: AskRequest):
    """
    Endpoint to ask questions about countries.
    Rate limited to 10 requests per minute per IP.
    """
    logger.info(f"Received request on /ask. Question length: {len(ask_request.question)}")
    
    # Input validation
    question = ask_request.question.strip()
    if not question:
        logger.warning("Empty question received.")
        raise HTTPException(status_code=400, detail="Question cannot be empty.")
        
    if len(question) > 300:
        logger.warning("Question too long.")
        raise HTTPException(status_code=400, detail="Question is too long (max 300 characters).")
        
    try:
        response = process_question(question)
        return response
    except Exception as e:
        logger.error(f"Unhandled error in /ask route: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error while processing question.")
