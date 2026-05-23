from langgraph.graph import StateGraph, END
from app.agents.state import AgentState
from app.agents.nodes import supervisor_node, researcher_node, writer_node, critic_node

def create_agent_graph():
    graph = StateGraph(AgentState)

    # Add nodes
    graph.add_node("supervisor", supervisor_node)
    graph.add_node("researcher", researcher_node)
    graph.add_node("writer", writer_node)
    graph.add_node("critic", critic_node)

    graph.add_conditional_edges(
        "supervisor",
        lambda state: state['current_agent'],
        {
            "researcher": "researcher",
            "writer": "writer",
            "critic": "critic"
        }
    )

    graph.add_edge("researcher", "writer")
    graph.add_edge("writer", "critic")
    
    # Decision function for critic: continue if score is low AND under max iterations
    def should_continue(state: AgentState) -> str:
        score_too_low = state['quality_score'] < 0.75
        under_max_iterations = state['iterations'] < state.get('max_iterations', 3)
        
        # Continue only if BOTH conditions are true
        if score_too_low and under_max_iterations:
            return 'continue'
        else:
            return 'end'
    
    graph.add_conditional_edges(
        "critic",
        should_continue,
        {
            'continue': 'writer',
            'end': END
        }
    )

    graph.set_entry_point("supervisor")

    return graph.compile()
