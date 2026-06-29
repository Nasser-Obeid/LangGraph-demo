"""Load the product catalog and run a simple keyword search over it."""

import csv

from src import config


def load_catalog() -> list[dict]:
    """Read every product from the CSV into a list of dictionaries.

    Each product looks like:
    {"name": ..., "category": ..., "price": ..., "description": ..., "stock": ...}
    """
    with open(config.PRODUCTS_CSV, newline="") as f:
        return list(csv.DictReader(f))


def search(query: str, k: int = 5) -> list[dict]:
    """Return up to `k` products whose text best matches the query.

    We score each product by how many words from the user's question also
    appear in the product (name + category + description ...). This is a tiny,
    zero-dependency stand-in for BM25 / vector search (see Module 8 on RAG).
    """
    words = set(query.lower().split())
    products = load_catalog()

    def score(product: dict) -> int:
        text = " ".join(product.values()).lower()
        return sum(1 for word in words if word in text)

    matches = [(score(p), p) for p in products]
    matches.sort(key=lambda pair: pair[0], reverse=True)
    return [product for points, product in matches if points > 0][:k]
