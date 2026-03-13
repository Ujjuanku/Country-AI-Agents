from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class AskRequest(BaseModel):
    """Request model for the /ask endpoint."""
    question: str = Field(..., description="The user's question about a country.")

class AskResponse(BaseModel):
    """Response model for the /ask endpoint."""
    answer: str = Field(..., description="The synthesized answer to the user's question.")

class CountryIntent(BaseModel):
    """Output from the Intent Detection node."""
    country: str = Field(..., description="The extracted country name.")
    fields: List[str] = Field(..., description="The list of specific fields requested (e.g., capital, population, currency, region, languages, flag).")

class ExtractedCountryData(BaseModel):
    """Structured data extracted from the tool node to be optionally passed along."""
    data: Dict[str, Any] = Field(default_factory=dict, description="The raw or filtered data from the API tool.")
    error: Optional[str] = Field(None, description="Any error encountered during tool execution.")
