from pydantic import BaseModel, Field, field_validator

class ResearchQueryRequest(BaseModel):
    query: str = Field(..., min_length=5, max_length=500)
    max_iterations: int = Field(default=3, ge=1, le=10)

    @field_validator('query')
    @classmethod
    def validate_query(cls, value:str) -> str:
        if not value.strip():
            raise ValueError("Query cannot be empty")
        return value


class ResearchQueryResponse(BaseModel):
    query: str
    research_notes: list[str]
    final_report: str
    quality_score: float
    sources: list[dict]
    iterations: int
    status: str

class ResearchStreamEvent(BaseModel):
    event_type: str
    agent_name: str
    data: dict
    timestamp: str