from typing import TypedDict, Optional
from app.models.schemas import CountryIntent, ExtractedCountryData

class AgentState(TypedDict):
    question: str
    intent: Optional[CountryIntent]
    tool_data: Optional[ExtractedCountryData]
    answer: Optional[str]
