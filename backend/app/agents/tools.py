from ddgs import DDGS
from app.services.pinecone_service import search_documents
from app.core.logger import log_agent

def web_search_tool(query: str) -> list[dict]:
    """Search the web using DuckDuckGo."""
    try:
        log_agent("web_search", f"Searching web for: '{query[:60]}...'")
        ddgs = DDGS()
        results = ddgs.text(query, max_results=5)
        
        # Normalize DuckDuckGo format to expected format
        normalized = [
            {
                "title": result.get("title", ""),
                "url": result.get("href", ""),
                "snippet": result.get("body", "")
            }
            for result in results
        ]
        
        log_agent("web_search", f"Found {len(normalized)} web results")
        return normalized
    except Exception as e:
        log_agent("web_search", f"Error in web search: {e}")
        print(f"Error in web search: {e}")
        return []

def pinecone_retrieval_tool(query: str) -> list[dict]:
    try:
        results = search_documents(query, top_k=5)
        return [
            {
                "id": match["id"],
                "content": match["metadata"].get("content", ""),
                "metadata": match["metadata"],
                "score": match["score"]
            }
            for match in results
        ]
    except Exception as e:
        print(f"Error retrieving from Pinecone: {e}")
        return [] 


def format_sources(sources: list[dict]) -> str:

    formatted_str = "Sources:\n"
    for i, source in enumerate(sources, start=1):
        title = source.get("title", "No title")
        url = source.get("url", "#")
        formatted_str += f"{i}. {title} - {url}\n"
    return formatted_str
        