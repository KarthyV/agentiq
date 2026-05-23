"""
Test to demonstrate the max_iterations fix
Shows that final_report is now properly set when max iterations is reached
"""

from app.agents.graph import create_agent_graph
from app.agents.state import AgentState

print("=" * 80)
print("Testing Max Iterations Fix")
print("=" * 80)

# Simulate a scenario where quality never reaches 0.75 threshold
# Should complete after max_iterations with final_report set to draft_report

initial_state: AgentState = {
    "query": "What is Python?",
    "research_notes": [],
    "final_report": "",
    "draft_report": "",
    "quality_score": 0.0,
    "sources": [],
    "iterations": 0,
    "current_agent": "",
    "max_iterations": 2,  # Set to 2 for quick testing
    "feedback": ""
}

print(f"\nQuery: {initial_state['query']}")
print(f"Max iterations: {initial_state['max_iterations']}")
print(f"Expected behavior: Should stop after 2 iterations even if score < 0.75")
print("\nRunning...")

graph = create_agent_graph()
result = graph.invoke(initial_state)

print("\n" + "=" * 80)
print("RESULTS:")
print("=" * 80)
print(f"Iterations completed: {result['iterations']}")
print(f"Final quality score: {result['quality_score']:.4f}")
print(f"Passed threshold (0.75)? {result['quality_score'] >= 0.75}")
print(f"\nFinal report length: {len(result['final_report'])} characters")
print(f"Draft report length: {len(result['draft_report'])} characters")

# The fix validation
if result['iterations'] >= initial_state['max_iterations']:
    if result['final_report']:
        print(f"\n✅ FIX VERIFIED: Max iterations reached, final_report is populated!")
        print(f"   Final report preview: {result['final_report'][:100]}...")
    else:
        print(f"\n❌ BUG STILL EXISTS: Max iterations reached but final_report is empty!")
else:
    if result['quality_score'] >= 0.75:
        print(f"\n✅ Report passed quality threshold before max iterations")
    else:
        print(f"\n⚠️  Unexpected: Stopped before max iterations without passing threshold")

print("\n" + "=" * 80)
