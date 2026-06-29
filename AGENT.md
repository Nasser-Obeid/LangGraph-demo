Project: Store Inquiry Chatbot with LangGraph
Overview

Build a simple workflow chatbot for store product inquiries using LangGraph with Grok API (xAI). The bot:

    Receives customer messages

    Classifies as spam or legitimate

    Routes to appropriate tools for product queries, recommendations, or CSV data access

Tech Stack

    LangGraph for workflow orchestration

    Grok API (xAI) as the LLM

    Python with standard data libraries

    Concepts from: M8 (RAG/retrieval), M9 (structured data), M10 (services), M11 (monitoring)

Core Workflow States
python

from typing import TypedDict, List, Optional, Literal
from datetime import datetime

class Message(TypedDict):
    role: Literal["user", "assistant", "system"]
    content: str
    timestamp: Optional[str]

class State(TypedDict):
    messages: List[Message]
    intent: Optional[Literal["spam", "product_query", "recommendation", "general"]]
    product_data: Optional[List[dict]]
    csv_result: Optional[List[dict]]
    answer: Optional[str]
    confidence: Optional[float]

Graph Nodes
1. classify_intent

Determines if message is spam or legitimate product inquiry.
python

def classify_intent(state: State) -> State:
    """Classify user message as spam, product_query, recommendation, or general"""
    last_msg = state["messages"][-1]["content"]
    # Use Grok to classify with a few-shot prompt
    # Return: state with intent field set

2. query_products

Search product catalog using embedded CSV data. (Reference: M8 vector/BM25 retrieval)
python

def query_products(state: State) -> State:
    """Query product database for relevant items"""
    # Load products.csv, use BM25 or semantic search
    # Return matching products in state["product_data"]

3. make_recommendation

Generate product recommendations based on user preferences.
python

def make_recommendation(state: State) -> State:
    """Generate recommendations using Grok + product data"""
    # Combine user context with product catalog
    # Return recommendation text

4. answer_general

Handle general inquiries not requiring data lookups.
python

def answer_general(state: State) -> State:
    """Answer general questions using Grok"""
    # Direct Grok response without tool calls

5. spam_handler

Reject spam messages with appropriate response.
python

def spam_handler(state: State) -> State:
    """Handle spam classification"""
    # Return polite rejection or nothing

6. route_by_intent

Router node to determine next step.
python

def route_by_intent(state: State) -> Literal["query_products", "make_recommendation", "answer_general", "spam_handler"]:
    """Route to appropriate node based on intent"""
    intent = state.get("intent")
    # Return node name

Tool Functions
load_product_catalog()
python

def load_product_catalog() -> List[dict]:
    """Load products from CSV. Returns list of {name, category, price, description}"""
    import csv
    with open("products.csv", "r") as f:
        return list(csv.DictReader(f))

search_products(query: str, k: int = 5)
python

def search_products(query: str, k: int = 5) -> List[dict]:
    """BM25/vector search over product catalog"""
    # Reference M8: BM25 or semantic retrieval

filter_by_category(category: str)
python

def filter_by_category(category: str) -> List[dict]:
    """Filter products by category"""

Grok API Client
python

import os
from grok import Grok

def get_grok_client():
    return Grok(api_key=os.environ.get("XAI_API_KEY"))

def grok_completion(messages: List[dict], temperature: float = 0.3):
    """Helper for Grok API calls"""
    client = get_grok_client()
    response = client.chat.completions.create(
        model="grok-1-latest",  # or "grok-2-latest" if available
        messages=messages,
        temperature=temperature,
        max_tokens=500
    )
    return response.choices[0].message.content

Workflow Definition
python

from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

# Build the graph
builder = StateGraph(State)

# Add nodes
builder.add_node("classify_intent", classify_intent)
builder.add_node("query_products", query_products)
builder.add_node("make_recommendation", make_recommendation)
builder.add_node("answer_general", answer_general)
builder.add_node("spam_handler", spam_handler)

# Add edges
builder.set_entry_point("classify_intent")
builder.add_conditional_edges("classify_intent", route_by_intent)
builder.add_edge("query_products", END)
builder.add_edge("make_recommendation", END)
builder.add_edge("answer_general", END)
builder.add_edge("spam_handler", END)

# Compile with memory
memory = MemorySaver()
graph = builder.compile(checkpointer=memory)

Prompts (Optimized)
Classification Prompt
text

Classify message intent: "spam" (promotional/unsolicited), "product_query" (asking about product), "recommendation" (seeking suggestions), "general" (other).

Message: {message}
Intent:

Product Query Prompt
text

Answer using only product data below. If no product matches, say "No matching products found."

Products:
{product_data}

Question: {question}
Answer:

Recommendation Prompt
text

Based on user interest: "{interest}"
Recommend 2-3 products from catalog. Format as numbered list with brief reason.

Products:
{products}
Recommendations:

Sample Data (products.csv)
csv

name,category,price,description,stock
Wireless Earbuds,Electronics,79.99,Noise-cancelling Bluetooth earbuds,45
Smart Watch,Electronics,199.00,Fitness tracking with heart rate monitor,32
Organic Coffee,Food,24.99,Fair-trade dark roast,60
Yoga Mat,Fitness,29.99,Eco-friendly non-slip mat,25
Laptop Stand,Office,45.50,Adjustable aluminum stand,18
Desk Lamp,Office,34.25,LED with wireless charging,12

Running the Application
python

import os
from langgraph.checkpoint import MemorySaver

# Set environment variable
os.environ["XAI_API_KEY"] = "your-api-key"

# Example usage
def run_chatbot(user_input: str):
    state = {
        "messages": [{"role": "user", "content": user_input}],
        "intent": None,
        "product_data": None,
        "csv_result": None,
        "answer": None,
        "confidence": None
    }
    
    result = graph.invoke(state, config={"configurable": {"thread_id": "user-1"}})
    return result.get("answer", "No response generated")

# Test
print(run_chatbot("Show me wireless earbuds under $100"))
print(run_chatbot("What coffee do you recommend?"))
print(run_chatbot("BUY NOW! 50% OFF!!"))  # Should be spam

Error Handling & Monitoring (M11 Reference)
python

import logging
import time
from prometheus_client import Counter, Histogram

# Metrics
requests_total = Counter("store_bot_requests", "Total requests", ["intent"])
latency_histogram = Histogram("store_bot_latency_seconds", "Request latency")

def logged_invoke(state, config):
    start = time.time()
    try:
        response = graph.invoke(state, config)
        requests_total.labels(intent=response.get("intent", "unknown")).inc()
        latency_histogram.observe(time.time() - start)
        return response
    except Exception as e:
        logging.error(f"Error: {e}")
        raise

Key Concepts Applied
Concept	Where Used
RAG (M8)	Product retrieval with CSV → prompt injection
BM25/Vector	search_products() for product lookup
Routing	Intent classification → conditional edges
Structured Data	CSV product catalog (KG-style)
Monitoring	Metrics/logging from M11
State Management	LangGraph State pattern
Environment Setup
bash

# Install dependencies
pip install langgraph grok pandas

# Set API key
export XAI_API_KEY="your-key-here"

# Run
python store_bot.py

Example Dialogue Flow
text

User: "I need wireless earbuds"

→ classify_intent: "product_query"
→ query_products: search for "wireless earbuds"
→ Returns: "Wireless Earbuds ($79.99): Noise-cancelling Bluetooth earbuds. In stock (45 units)."

---

User: "What should I buy for a gift?"

→ classify_intent: "recommendation"
→ make_recommendation: "Based on your gift interest: Smart Watch ($199) - great for fitness tracking; Desk Lamp ($34.25) - nice office gift."

Implementation Notes

    Use Grok sparingly - classify_intent and answer_general only. Product queries use BM25/search.

    Load CSV once at startup for performance.

    Keep prompts short - Grok handles concise instructions well.

    Test spam detection - Promotional language, all caps, unsolicited offers.