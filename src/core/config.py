import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file from project root
env_path = Path(__file__).resolve().parent.parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

# Fixed Model & Token Configuration (Groq SDK)
HARDCODED_MODEL: str = "openai/gpt-oss-120b"
MAX_TOKENS: int = 1024

# Timeout Control
REQUEST_TIMEOUT_SECONDS: float = float(os.getenv("REQUEST_TIMEOUT_SECONDS", "30.0"))

# Groq API Key (strip whitespace/leading spaces if present)
GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "").strip()
