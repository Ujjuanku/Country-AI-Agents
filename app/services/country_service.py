import logging
from typing import Dict, Any
from tenacity import retry, wait_exponential, stop_after_attempt, retry_if_exception_type
from cachetools import TTLCache, cached
from app.agent.graph import graph
from app.models.schemas import AskResponse

logger = logging.getLogger("app.services")

# In-memory only cache (ttl 10 minutes, max 100 items)
service_cache = TTLCache(maxsize=100, ttl=600)

class AgentInvocationError(Exception):
    pass

@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    retry=retry_if_exception_type(AgentInvocationError),
    reraise=True
)
def invoke_agent_with_retry(question: str) -> Dict[str, Any]:
    """Invokes the LangGraph agent with exponential backoff on failure."""
    try:
        logger.info(f"Invoking agent graph for question: {question}")
        result = graph.invoke({"question": question})
        return result
    except Exception as e:
        logger.error(f"Error during agent invocation: {str(e)}")
        raise AgentInvocationError(f"Failed to invoke agent: {str(e)}")

@cached(cache=service_cache)
def process_question(question: str) -> AskResponse:
    """Processes the user question, using cache if available."""
    logger.info(f"Processing question: {question}")
    
    try:
        # Tenacity retry logic handles transient errors here
        result = invoke_agent_with_retry(question)
        answer = result.get("answer", "I'm sorry, I couldn't generate an answer.")
        return AskResponse(answer=answer)
    except AgentInvocationError as e:
        logger.error(f"Agent invocation failed after retries: {str(e)}")
        return AskResponse(answer="We are currently experiencing issues processing your request. Please try again later.")
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        return AskResponse(answer="An unexpected error occurred while processing your question.")
