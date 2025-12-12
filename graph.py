from langgraph.graph import StateGraph, END
from state import AgentState
from agents import script_node, storyboard_node, video_generation_node, compilation_node, analysis_node

def create_graph():
    workflow = StateGraph(AgentState)
    
    workflow.add_node("script_generator", script_node)
    workflow.add_node("analysis_node", analysis_node)
    workflow.add_node("storyboard_agent", storyboard_node)
    workflow.add_node("video_generator", video_generation_node)
    workflow.add_node("compiler", compilation_node)
    
    workflow.set_entry_point("script_generator")
    
    workflow.add_edge("script_generator", "analysis_node")
    workflow.add_edge("analysis_node", "storyboard_agent")
    workflow.add_edge("storyboard_agent", "video_generator")
    workflow.add_edge("video_generator", "compiler")
    workflow.add_edge("compiler", END)
    
    return workflow.compile()
