from typing import TypedDict

class AgentState(TypedDict):
    query: str
    research_notes: list[str]
    draft_report: str
    final_report: str
    quality_score: float
    sources: list[dict]
    iterations: int
    current_agent: str
    max_iterations: int
    feedback: str
