"""
Demo script to test the new logging system
Run this to see all the different log tags in action
"""

from app.core.logger import log_http, log_sql, log_agent, log_pinecone, log_stream

print("\n" + "=" * 80)
print("LOGGING SYSTEM DEMO - All Tags")
print("=" * 80 + "\n")

# Simulate different types of logs
log_http("POST /auth/register - Email: demo@example.com")
log_http("POST /auth/register - SUCCESS: User created | ID: 123")

log_sql("Saving research to database | User ID: 123 | Iterations: 2")
log_sql("Research saved successfully | ID: 456")

log_agent("supervisor", "Starting supervision for query: 'What is AI?'")
log_agent("supervisor", "Routing to agent: researcher")
log_agent("researcher", "Starting research for: 'What is AI?'")
log_agent("researcher", "Searching web sources...")
log_agent("researcher", "Searching knowledge base...")
log_agent("researcher", "Completed research: 5 web sources, 3 knowledge base entries")
log_agent("writer", "Writing report (iteration 1)")
log_agent("writer", "Report draft completed: 1234 characters")
log_agent("critic", "Evaluating report quality (iteration 1)")
log_agent("critic", "Quality score: 0.6500 | Threshold: 0.75 | NEEDS IMPROVEMENT")
log_agent("critic", "Generated improvement feedback for next iteration")
log_agent("writer", "Revising report (iteration 2)")
log_agent("writer", "Report revision completed: 1567 characters")
log_agent("critic", "Evaluating report quality (iteration 2)")
log_agent("critic", "Quality score: 0.7800 | Threshold: 0.75 | PASS ✓")

log_pinecone("Searching for: 'AI and machine learning' | Top K: 5")
log_pinecone("Found 3 results | Best score: 0.4214")
log_pinecone("Storing document: doc_123 | Content length: 245 chars")
log_pinecone("Document stored successfully: doc_123")

log_stream("Starting stream for query: 'What is quantum computing?'")
log_stream("Executing agent graph...")
log_stream("Research completed: 8 notes")
log_stream("Report written: 1456 characters")
log_stream("Quality evaluation: 0.8200 | Iterations: 2")
log_stream("Saving research to database for user 123")
log_stream("Research saved successfully | Sending complete event")

print("\n" + "=" * 80)
print("DEMO COMPLETE - All log tags displayed")
print("=" * 80 + "\n")

print("When you run the actual server, you'll see these logs in real-time!")
print("Try: poetry run python main.py\n")
