import logging
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from app.agent.state import AgentState
from app.models.schemas import CountryIntent
from app.tools.rest_countries_tool import get_country_info

logger = logging.getLogger("app.agent")

# Initialize LLM
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

def detect_intent(state: AgentState) -> AgentState:
    """Extracts country and requested fields from the user question."""
    question = state["question"]
    logger.info(f"Detecting intent for question: {question}")
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are an AI assistant that extracts country data queries. "
                   "Given a user question, extract the 'country' name and the specific 'fields' they are asking about. "
                   "Supported fields are: capital, population, currency, region, languages, flag. "
                   "Return the result perfectly matching the requested schema. "
                   "If you cannot determine the country or fields, do your best to extract what you can or return empty/default values."),
        ("user", "{question}")
    ])
    
    chain = prompt | llm.with_structured_output(CountryIntent)
    intent = chain.invoke({"question": question})
    
    logger.info(f"Detected intent: {intent.model_dump() if intent else None}")
    return {"intent": intent}
    
def fetch_country_data(state: AgentState) -> AgentState:
    """Invokes the REST Countries API tool."""
    intent = state.get("intent")
    
    if not intent or not intent.country:
        from app.models.schemas import ExtractedCountryData
        return {"tool_data": ExtractedCountryData(error="Could not determine the country from the question.")}
        
    logger.info(f"Fetching data for country: {intent.country}, fields: {intent.fields}")
    tool_data = get_country_info(intent.country, intent.fields)
    
    return {"tool_data": tool_data}
    
def synthesize_answer(state: AgentState) -> AgentState:
    """Generates the final natural language answer."""
    question = state["question"]
    tool_data = state.get("tool_data")
    
    if tool_data and tool_data.error:
        logger.warning(f"Tool error encountered: {tool_data.error}")
        return {"answer": f"I'm sorry, I couldn't answer your question. {tool_data.error}"}
        
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a helpful and professional AI assistant. "
                   "Answer the user's question about a country using ONLY the provided structured data. "
                   "Do not use outside knowledge. If the data says 'Not provided', state that the information isn't available. "
                   "Keep your answer concise and direct."),
        ("user", "Question: {question}\n\nData: {data}")
    ])
    
    chain = prompt | llm
    response = chain.invoke({
        "question": question,
        "data": tool_data.data if tool_data else {}
    })
    
    logger.info("Answer synthesized successfully.")
    return {"answer": response.content}
