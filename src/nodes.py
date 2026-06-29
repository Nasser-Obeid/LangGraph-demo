"""The graph nodes.

Each node is a function that takes the State, does one job (maybe calls Grok,
maybe looks at the catalog), updates a field, and returns the State.
The router function decides which node runs after classification.

State is a Pydantic model, so we use attribute access: `state.messages`,
`state.answer = ...` (not `state["messages"]`).
"""

from src import catalog
from src.llm import chat
from src.state import State

VALID_INTENTS = ["spam", "product_query", "recommendation", "general"]


def _last_user_message(state: State) -> str:
    """Grab the text of the most recent message the user sent."""
    return state.messages[-1].content


def _format_products(products: list[dict]) -> str:
    """Turn product dicts into readable lines to drop into a prompt."""
    return "\n".join(
        f"- {p['name']} ({p['category']}, ${p['price']}): "
        f"{p['description']} [stock: {p['stock']}]"
        for p in products
    )


def classify_intent(state: State) -> State:
    """Decide what the user wants: spam, product_query, recommendation, or general."""
    reply = chat(
        [
            {
                "role": "system",
                "content": (
                    "Classify the customer message into exactly one word: "
                    "spam (promotional/unsolicited), product_query (asking about a "
                    "product), recommendation (wants suggestions), or general "
                    "(anything else). Answer with only that one word."
                ),
            },
            {"role": "user", "content": _last_user_message(state)},
        ],
        temperature=0,
    )
    intent = reply.strip().lower()
    # Fall back to "general" if Grok returns something unexpected.
    state.intent = intent if intent in VALID_INTENTS else "general"
    return state


def route_by_intent(state: State) -> str:
    """Pick the next node based on the intent we just classified."""
    return {
        "spam": "spam_handler",
        "product_query": "query_products",
        "recommendation": "make_recommendation",
        "general": "answer_general",
    }[state.intent]


def query_products(state: State) -> State:
    """Find matching products, then let Grok answer using only that data (RAG)."""
    question = _last_user_message(state)
    products = catalog.search(question)
    state.products = products

    if not products:
        state.answer = "No matching products found."
        return state

    state.answer = chat(
        [
            {
                "role": "system",
                "content": "Answer using only the product data provided. Be concise.",
            },
            {
                "role": "user",
                "content": f"Products:\n{_format_products(products)}\n\nQuestion: {question}",
            },
        ]
    )
    return state


def make_recommendation(state: State) -> State:
    """Suggest 2-3 products from the catalog based on the user's interest."""
    interest = _last_user_message(state)
    products = catalog.load_catalog()
    state.products = products

    state.answer = chat(
        [
            {
                "role": "system",
                "content": "Recommend 2-3 products as a short numbered list, "
                "each with a brief reason.",
            },
            {
                "role": "user",
                "content": f"User interest: {interest}\n\nProducts:\n{_format_products(products)}",
            },
        ]
    )
    return state


def answer_general(state: State) -> State:
    """Answer a general question directly with Grok (no catalog lookup)."""
    state.answer = chat(
        [
            {
                "role": "system",
                "content": "You are a friendly store assistant. Keep answers short.",
            },
            {"role": "user", "content": _last_user_message(state)},
        ]
    )
    return state


def spam_handler(state: State) -> State:
    """Politely refuse messages classified as spam (no LLM call needed)."""
    state.answer = "This message looks like spam, so I won't process it."
    return state
