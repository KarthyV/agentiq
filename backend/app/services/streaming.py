from datetime import datetime
import json

from app.agents.graph import create_agent_graph
from app.agents.state import AgentState
from app.services.research import save_research
from app.core.logger import log_stream


def create_stream_event(event_type:str, agent_name:str, data:dict) -> str:
    event = {
        "event_type": event_type,
        "agent_name": agent_name,
        "data": data,
        "timestamp": datetime.utcnow().isoformat()
    }

    return f"data: {json.dumps(event)}\n\n"

def stream_agent_progress(initial_state: AgentState, max_iterations: int = 3, current_user: int = 0):

    log_stream(f"Starting stream for query: '{initial_state['query'][:50]}...'")
    yield create_stream_event("start", "supervisor", {"query": initial_state['query']})

    log_stream("Executing agent graph...")
    graph = create_agent_graph()
    result = graph.invoke(initial_state)

    # Yield step events for each agent that ran
    if result["research_notes"]:
        log_stream(f"Research completed: {len(result['research_notes'])} notes")
        yield create_stream_event(
            "agent_step",
            "research",
            {"notes_count": len(result["research_notes"])}
        )
    
    if result["draft_report"]:
        log_stream(f"Report written: {len(result['draft_report'])} characters")
        yield create_stream_event(
            "agent_step",
            "writer",
            {"report_length": len(result["draft_report"])}
        )
    
    if result["quality_score"] > 0:
        log_stream(f"Quality evaluation: {result['quality_score']:.4f} | Iterations: {result['iterations']}")
        yield create_stream_event(
            "agent_step",
            "critic",
            {"score": result["quality_score"]}
        )

    log_stream(f"Saving research to database for user {current_user}")
    save_research(
        user_id=current_user,  # Replace with actual user ID
        query=result['query'],
        research_notes=result['research_notes'],
        draft_report=result['draft_report'],
        final_report=result['final_report'],
        quality_score=result['quality_score'],
        sources=result['sources'],
        iterations=result['iterations'],
    )
    
    log_stream("Research saved successfully | Sending complete event")
    # Yield complete event
    yield create_stream_event(
        "complete",
        "critic",
        result  # Final state
    )