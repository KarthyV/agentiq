from app.core.db import get_db
from app.models.research import ResearchHistory
from app.models.session import Session
from fastapi import APIRouter, Depends, HTTPException, status
from app.schemas.research import ResearchQueryRequest, ResearchQueryResponse
from app.agents.state import AgentState
from app.services.auth import get_current_user
from app.agents.graph import create_agent_graph
from fastapi.responses import StreamingResponse
from app.services.streaming import stream_agent_progress
from app.core.logger import log_http
import json

research_router = APIRouter(prefix="/research", tags=["research"])


@research_router.post('/query', status_code=status.HTTP_200_OK, response_model=None)
async def research_query(request: ResearchQueryRequest, current_user: dict = Depends(get_current_user)):
    log_http(f"POST /research/query - User: {current_user['email']} | Query: '{request.query[:50]}...'")
    try:
        initial_state: AgentState = {
            "query": request.query,
            "research_notes": [],
            "final_report": "",
            "draft_report": "",
            "quality_score": 0.0,
            "sources": [],
            "iterations": 0,
            "current_agent": "",
            "max_iterations": request.max_iterations,
            "feedback": ""
        }

        log_http(f"Starting streaming research | Max iterations: {request.max_iterations}")
        return StreamingResponse(
            stream_agent_progress(initial_state, max_iterations=request.max_iterations, current_user=current_user.get('user_id')),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-cache", "Connection": "keep-alive", "X-Accel-Buffering": "no"}
        )

    except Exception as e:
        log_http(f"POST /research/query - ERROR: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Research failed: {str(e)}"
        )
    

@research_router.get('/history', status_code=status.HTTP_200_OK)
async def research_history(current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    log_http(f"GET /research/history - User: {current_user['email']}")
    try:
        research_history = db.query(ResearchHistory).filter(ResearchHistory.user_id == current_user['user_id']).order_by(ResearchHistory.created_at.desc()).all()
        log_http(f"GET /research/history - Found {len(research_history)} records")
        return research_history
    except Exception as e:
        log_http(f"GET /research/history - ERROR: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch research history: {str(e)}"
        )