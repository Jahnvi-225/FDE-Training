from src.prompts.book_v1 import SYSTEM_PROMPT as BOOK_V1
from src.prompts.book_v2 import SYSTEM_PROMPT as BOOK_V2
from src.prompts.book_v3 import SYSTEM_PROMPT as BOOK_V3
from src.prompts.structured_v1 import SYSTEM_PROMPT as STRUCTURED_V1

PROMPT_VERSIONS: dict[str, str] = {
    "book_v1": BOOK_V1,
    "book_v2": BOOK_V2,
    "book_v3": BOOK_V3,
    "structured_v1": STRUCTURED_V1,
}

__all__ = ["PROMPT_VERSIONS"]
