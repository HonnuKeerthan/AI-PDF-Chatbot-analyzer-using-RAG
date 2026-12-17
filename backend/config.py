"""Settings. Secrets come from .env and are never hardcoded."""
import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")
UPLOADS, VECTORS, DB = ROOT / "uploads", ROOT / "vector_db", ROOT / "app.db"
UPLOADS.mkdir(exist_ok=True)
LLM_MODEL = os.getenv("LLM_MODEL", "openai/gpt-oss-20b")
MAX_BYTES = 10 * 1024 * 1024
MAX_DISTANCE = 0.8  # relevance filter: lower is stricter
