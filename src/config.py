"""Project settings and a tiny .env loader (no extra libraries needed)."""

import os
from pathlib import Path

# Useful paths. ROOT is the project folder (one level up from src/).
ROOT = Path(__file__).resolve().parent.parent
PRODUCTS_CSV = ROOT / "data" / "products.csv"


def _load_env() -> None:
    """Read `KEY=value` lines from the .env file into environment variables.

    We do this by hand so the project has no dependency on python-dotenv.
    Lines that are blank or start with `#` are ignored.
    """
    env_file = ROOT / ".env"
    if not env_file.exists():
        return
    for line in env_file.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())


_load_env()

# xAI / Grok settings. The API is OpenAI-compatible, so we just need a key,
# a model name, and the base URL.
XAI_API_KEY = os.environ.get("XAI_API_KEY", "")
XAI_MODEL = os.environ.get("XAI_MODEL", "grok-3")
XAI_BASE_URL = os.environ.get("XAI_BASE_URL", "https://api.x.ai/v1")
