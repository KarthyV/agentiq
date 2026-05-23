"""
Quick test to demonstrate the improved quality scoring system
"""
from app.agents.graph import create_agent_graph
from app.agents.state import AgentState

print("=" * 70)
print("Testing Improved Quality Scoring & Iteration System")
print("=" * 70)

# Test with a simple query
initial_state: AgentState = {
    "query": "What are the key features of Python programming language?",
    "research_notes": [],
    "final_report": "",
    "draft_report": "",
    "quality_score": 0.0,
    "sources": [],
    "iterations": 0,
    "current_agent": "",
    "max_iterations": 3,  # Allow up to 3 iterations
    "feedback": ""
}

print(f"\nQuery: {initial_state['query']}")
print(f"Max iterations allowed: {initial_state['max_iterations']}")
print("\nRunning research workflow...\n")

graph = create_agent_graph()
result = graph.invoke(initial_state)

print("-" * 70)
print("RESULTS:")
print("-" * 70)
print(f"Total iterations completed: {result['iterations']}")
print(f"Final quality score: {result['quality_score']:.4f}")
print(f"Research notes collected: {len(result['research_notes'])}")
print(f"Final report length: {len(result['final_report'])} characters")
print(f"Had to improve? {result.get('feedback', 'No') != ''}")
print("\n" + "=" * 70)
