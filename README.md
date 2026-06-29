# 🛍️ Store Inquiry Chatbot (LangGraph + Grok)

A small, beginner-friendly chatbot that answers questions about a store's products.
It is built with **[LangGraph](https://langchain-ai.github.io/langgraph/)** for the
workflow and **Grok (xAI)** as the language model.

This project is a teaching example. The code is kept deliberately simple so you can
read every file in a few minutes. It continues directly from the LangGraph concepts in
`notebook/playground.ipynb` (state, nodes, conditional edges).

---

## What it does

When a customer sends a message, the bot:

1. **Classifies** the message into one of four intents.
2. **Routes** it to the matching handler.
3. **Answers** (using the product catalog when needed).

```mermaid
graph TD
    START([user message]) --> C[classify_intent]
    C -->|product_query| Q[query_products]
    C -->|recommendation| R[make_recommendation]
    C -->|general| G[answer_general]
    C -->|spam| S[spam_handler]
    Q --> E([answer])
    R --> E
    G --> E
    S --> E
```

| Intent           | Example message                     | What happens                                  |
| ---------------- | ----------------------------------- | --------------------------------------------- |
| `product_query`  | "Show me wireless earbuds under $100" | Search the catalog, answer using that data    |
| `recommendation` | "What should I buy as a gift?"       | Grok suggests 2–3 products from the catalog   |
| `general`        | "What are your opening hours?"       | Grok answers directly                         |
| `spam`           | "BUY NOW!!! 50% OFF!!!"              | Politely refuses (no API call)                |

---

## Setup

You need Python 3.12+ and an [xAI API key](https://console.x.ai).

```bash
# 1. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Add your API key
cp .template.env .env
#    then open .env and paste your real XAI_API_KEY
```

> **Heads up about credits:** Grok models such as `grok-3` require credits on your xAI
> account. If you see a `403 ... no credits or licenses` error, add credits at
> [console.x.ai](https://console.x.ai). You can switch models any time by changing
> `XAI_MODEL` in `.env` — no code changes needed.

---

## Run it

```bash
python main.py
```

This sends four example messages (one of each intent) through the bot and prints the
replies. To use your own message, import the helper:

```python
from main import run_chatbot

print(run_chatbot("Do you have a yoga mat?"))
```

---

## Project structure

```
langchain-demo/
├── main.py              # entry point: run_chatbot() + demo examples
├── data/
│   └── products.csv     # the product catalog (name, category, price, ...)
├── src/
│   ├── config.py        # settings + a tiny .env loader
│   ├── llm.py           # chat() — one call to the Grok API
│   ├── catalog.py       # load + keyword-search the products
│   ├── state.py         # the State that flows through the graph
│   ├── nodes.py         # the graph's nodes (classify, route, answer...)
│   └── graph.py         # wires the nodes into a workflow
├── requirements.txt
└── .template.env        # copy to .env and add your key
```

`notebook/playground.ipynb` is a separate learning sandbox and is not used by the app.

---

## How the code works

The whole idea of LangGraph is a **State** that travels through **nodes**. Each node is a
plain function: it receives the state, does one job, updates a field, and returns the
state.

- **`state.py`** — defines `State` as a **Pydantic** model: the container of variables
  (the message, the chosen `intent`, any `products` we found, and the final `answer`).
  Pydantic validates this data at runtime, so bad input fails with a clear error.
- **`nodes.py`** — the functions that do the work:
  - `classify_intent` asks Grok for one word: `spam` / `product_query` /
    `recommendation` / `general`.
  - `route_by_intent` looks at that word and returns the name of the next node.
  - `query_products`, `make_recommendation`, `answer_general`, `spam_handler` each
    produce the final `answer`.
- **`graph.py`** — connects everything: start at `classify_intent`, branch with
  `add_conditional_edges`, and every handler ends the workflow.
- **`catalog.py`** — `search()` ranks products by how many query words appear in them.
  It is a tiny stand-in for the BM25 / vector search you saw in the RAG module — same
  idea (find relevant text, feed it to the model), no extra libraries.
- **`llm.py`** — one function, `chat()`, that posts your messages to Grok and returns the
  reply. (xAI's API uses the same format as OpenAI's.)

---

## Try changing things

- **Add a product:** add a row to `data/products.csv`. That's it.
- **Change a reply's style:** edit the `system` prompt inside the matching node in
  `src/nodes.py`.
- **Add a new intent:** add it to `VALID_INTENTS` and the classification prompt in
  `nodes.py`, write a new handler node, then register it in `route_by_intent` and
  `graph.py`.
- **Switch models:** set `XAI_MODEL` in `.env` (e.g. a faster/cheaper mini model).
