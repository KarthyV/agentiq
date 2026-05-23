from langchain_groq import ChatGroq
from app.core.config import settings

def init_ai_mode():
    llm = ChatGroq(model = 'llama-3.3-70b-versatile', api_key=settings.groq_api_key, temperature=0.7, max_tokens=1024)
    return llm