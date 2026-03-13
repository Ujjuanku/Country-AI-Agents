from langgraph.graph import StateGraph, END
from app.agent.state import AgentState
from app.agent.nodes import detect_intent, fetch_country_data, synthesize_answer

def build_graph():
    """Builds and compiles the LangGraph."""
    workflow = StateGraph(AgentState)
    
    # Add nodes (renamed to not conflict with AgentState keys)
    workflow.add_node("intent_node", detect_intent)
    workflow.add_node("tool_node", fetch_country_data)
    workflow.add_node("synthesize_node", synthesize_answer)
    
    # Add edges
    workflow.set_entry_point("intent_node")
    workflow.add_edge("intent_node", "tool_node")
    workflow.add_edge("tool_node", "synthesize_node")
    workflow.add_edge("synthesize_node", END)
    
    # Compile
    return workflow.compile()

# Global graph instance
graph = build_graph()
