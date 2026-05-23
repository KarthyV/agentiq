# from app.agents.nodes import supervisor_node
# from app.agents.state import AgentState
# from app.agents.graph import create_agent_graph

# # Create initial state
# initial_state: AgentState = {
#     "query": "What are the latest AI trends in 2025?",
#     "research_notes": [],
#     "draft_report": "",
#     "final_report": "",
#     "quality_score": 0.0,
#     "sources": [],
#     "iterations": 0,
#     "current_agent": ""
# }

# # Call supervisor node
# result = supervisor_node(initial_state)

# graph = create_agent_graph()
# # result_graph = graph.invoke(initial_state)

# # print(f"Query: {result['query']}")
# # print(f"Supervisor routed to: {result['current_agent']}")

# # print("=== Final State ===")
# # print(f"Query: {result['query']}")
# # print(f"Research Notes: {result['research_notes']}")
# # print(f"Draft Report: {result['draft_report']}")
# # print(f"Final Report: {result['final_report']}")
# # print(f"Quality Score: {result['quality_score']}")
# # print(f"Current Agent: {result['current_agent']}")

# print("Starting graph execution...")
# print(f"Initial state: {initial_state}")

# # Try to invoke
# try:
#     result = graph.invoke(initial_state)
#     print(f"Result: {result}")
# except Exception as e:
#     print(f"Error: {e}")
#     import traceback
#     traceback.print_exc()

# from app.agents.graph import create_agent_graph
# from app.agents.state import AgentState

# # Create the graph
# graph = create_agent_graph()

# # Create initial state
# initial_state: AgentState = {
#     "query": "What are the top 3 emerging AI trends in 2025?",
#     "research_notes": [],
#     "draft_report": "",
#     "final_report": "",
#     "quality_score": 0.0,
#     "sources": [],
#     "iterations": 0,
#     "current_agent": ""
# }

# print("=" * 60)
# print("Starting Agent Workflow Test")
# print("=" * 60)
# print(f"\nQuery: {initial_state['query']}\n")

# # Run the graph
# try:
#     result = graph.invoke(initial_state)
    
#     print("=" * 60)
#     print("Workflow Complete")
#     print("=" * 60)
#     print(f"\nResearch Notes ({len(result['research_notes'])} items):")
#     for i, note in enumerate(result['research_notes'], 1):
#         print(f"  {i}. {note[:80]}...")
    
#     print(f"\nDraft Report:\n{result['draft_report'][:300]}...")
    
#     print(f"\nFinal Report:\n{result['final_report'][:300]}...")
    
#     print(f"\nQuality Score: {result['quality_score']}")
#     print(f"Iterations: {result['iterations']}")
#     print(f"Final Agent: {result['current_agent']}")
    
# except Exception as e:
#     print(f"Error: {e}")
#     import traceback
#     traceback.print_exc()


from app.services.pinecone_service import (
    embed_text,
    store_documents,
    search_documents,
    pinecone_index
)

print("=" * 60)
print("Testing Pinecone Integration")
print("=" * 60)

# Test 1: Embed text
print("\n1. Testing text embedding...")
query = "artificial intelligence trends 2025"
embedding = embed_text(query)
print(f"   Query: {query}")
print(f"   Embedding dimension: {len(embedding)}")
print(f"   First 5 values: {embedding[:5]}")

# Test 2: Store documents
print("\n2. Storing test documents...")
test_docs = [
    {
        "id": "doc_001",
        "content": "Large language models are revolutionizing AI in 2025",
        "metadata": {"source": "web", "url": "example.com/1"}
    },
    {
        "id": "doc_002",
        "content": "Multimodal AI systems combining text, vision, and audio",
        "metadata": {"source": "web", "url": "example.com/2"}
    },
    {
        "id": "doc_003",
        "content": "Quantum computing advances accelerate AI research",
        "metadata": {"source": "web", "url": "example.com/3"}
    }
]

for doc in test_docs:
    store_documents(doc["id"], doc["content"], doc["metadata"])
    print(f"   Stored: {doc['id']}")

# Test 3: Search documents
print("\n3. Searching for documents...")
search_query = "language models and AI trends"
results = search_documents(search_query, top_k=3)

print(f"   Search query: {search_query}")
print(f"   Results found: {len(results)}")
for i, result in enumerate(results, 1):
    print(f"\n   Result {i}:")
    print(f"     ID: {result['id']}")
    print(f"     Score: {result['score']:.4f}")
    print(f"     Metadata: {result['metadata']}")

print("\n" + "=" * 60)
print("Pinecone Integration Test Complete")
print("=" * 60)