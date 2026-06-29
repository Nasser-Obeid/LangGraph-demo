"""A one-function wrapper around the Grok (xAI) chat API."""

import requests

from src import config


def chat(messages: list[dict], temperature: float = 0.3, max_tokens: int = 500) -> str:
    """Send chat messages to Grok and return the reply text.

    `messages` is a list of dicts like {"role": "user", "content": "hello"}.
    Roles can be "system", "user", or "assistant" (standard chat format).
    """
    if not config.XAI_API_KEY:
        raise RuntimeError(
            "XAI_API_KEY is not set. Copy .template.env to .env and add your key."
        )

    response = requests.post(
        f"{config.XAI_BASE_URL}/chat/completions",
        headers={"Authorization": f"Bearer {config.XAI_API_KEY}"},
        json={
            "model": config.XAI_MODEL,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        },
        timeout=30,
    )

    # If the API rejects the request, show xAI's own message (e.g. "no credits")
    # instead of a bare HTTP error, so the cause is obvious.
    if not response.ok:
        detail = response.json().get("error", response.text)
        raise RuntimeError(
            f"xAI API error {response.status_code} (model '{config.XAI_MODEL}'): {detail}"
        )

    return response.json()["choices"][0]["message"]["content"].strip()
