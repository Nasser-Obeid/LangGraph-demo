"""Wire the nodes together into a LangGraph workflow.

Flow:
    classify_intent ─▶ (router) ─▶ one of the four handler nodes ─▶ END
"""

from langgraph.graph import END, StateGraph

from src import nodes
from src.state import State


def build_graph():
    """Build and compile the store chatbot workflow."""
    graph = StateGraph(State)

    # 1. Register every node by name.
    graph.add_node("classify_intent", nodes.classify_intent)
    graph.add_node("query_products", nodes.query_products)
    graph.add_node("make_recommendation", nodes.make_recommendation)
    graph.add_node("answer_general", nodes.answer_general)
    graph.add_node("spam_handler", nodes.spam_handler)

    # 2. Always start by classifying the message.
    graph.set_entry_point("classify_intent")

    # 3. After classifying, the router sends us to exactly one handler.
    graph.add_conditional_edges(
        "classify_intent",
        nodes.route_by_intent,
        {
            "query_products": "query_products",
            "make_recommendation": "make_recommendation",
            "answer_general": "answer_general",
            "spam_handler": "spam_handler",
        },
    )

    # 4. Every handler finishes the workflow.
    graph.add_edge("query_products", END)
    graph.add_edge("make_recommendation", END)
    graph.add_edge("answer_general", END)
    graph.add_edge("spam_handler", END)

    return graph.compile()
