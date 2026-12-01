import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file from project root
env_path = Path(__file__).resolve().parent.parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

# Fixed Model & Token Configuration (Groq SDK)
HARDCODED_MODEL: str = "openai/gpt-oss-120b"
MAX_TOKENS: int = 1024

# Embedding Configuration (Gemini)
EMBEDDING_MODEL: str = "gemini-embedding-001"
EMBEDDING_DIMENSIONS: int = 768

# Timeout Control
REQUEST_TIMEOUT_SECONDS: float = float(os.getenv("REQUEST_TIMEOUT_SECONDS", "30.0"))

# API Keys & Database URL (strip whitespace/leading spaces if present)
GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "").strip()
GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "").strip()
DATABASE_URL: str = os.getenv("DATABASE_URL", "").strip()
