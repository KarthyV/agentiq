from app.models.research import ResearchHistory
from app.core.db import SessionLocal
from app.core.logger import log_sql
import json
from datetime import datetime, timezone
from app.services.pinecone_service import store_documents

def save_research(
    user_id: int,
    query: str,
    research_notes: list[str],
    draft_report: str,
    final_report: str,
    quality_score: float,
    sources: list[dict],
    iterations: int,
) -> ResearchHistory:
    log_sql(f"Saving research to database | User ID: {user_id} | Iterations: {iterations}")
    db = SessionLocal()
    try:
        research = ResearchHistory(
            user_id=user_id,
            query=query,
            research_notes=json.dumps(research_notes),
            draft_report=draft_report,
            final_report=final_report,
            quality_score=quality_score,
            sources=json.dumps(sources),
            iterations=iterations,
            status="completed",
            tokens_used=0,  # Can calculate later
            cost_estimate=0.0  # Can calculate later
        )

        db.add(research)
        db.commit()
        db.refresh(research)

        store_documents(
            f"{user_id}_{datetime.now(timezone.utc)}",
            content="\n".join(research_notes),
            metadata={
                'sources': json.dumps(sources),
                'quality_score': quality_score,
                'user_id': user_id,
            }
        )

        log_sql(f"Research saved successfully | ID: {research.id}")
        return research
    except Exception as e:
        db.rollback()
        log_sql(f"Error saving research: {str(e)}")
        raise e
    finally:
        db.close()