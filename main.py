"""Run the store chatbot from the command line.

    python main.py            # run the built-in examples
"""

from src.graph import build_graph
from src.state import Message, State

# Build the workflow once when the program starts.
workflow = build_graph()


def run_chatbot(user_input: str) -> str:
    """Send one message through the workflow and return the bot's answer."""
    state = State(messages=[Message(role="user", content=user_input)])
    # invoke() returns the final state as a plain dict.
    result = workflow.invoke(state)
    return result["answer"]


if __name__ == "__main__":
    examples = [
        "Show me wireless earbuds under $100",   # -> product_query
        "What should I buy as a gift?",          # -> recommendation
        "What are your opening hours?",          # -> general
        "BUY NOW!!! 50% OFF LIMITED TIME!!!",    # -> spam
    ]
    for text in examples:
        print(f"\nUser: {text}")
        print(f"Bot:  {run_chatbot(text)}")
