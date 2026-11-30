"""Mock library book data and tool definitions for LLM tool-calling demonstration."""

import json
from typing import Any

MOCK_BOOKS: dict[str, dict[str, Any]] = {
    "BOOK1001": {
        "book_id": "BOOK1001",
        "title": "Atomic Habits",
        "author": "James Clear",
        "genre": "Self-help",
        "status": "Available",
        "total_copies": 5,
        "available_copies": 3,
    },
    "BOOK1002": {
        "book_id": "BOOK1002",
        "title": "The Hobbit",
        "author": "J.R.R. Tolkien",
        "genre": "Fantasy",
        "status": "Borrowed",
        "total_copies": 4,
        "available_copies": 0,
    },
    "BOOK1003": {
        "book_id": "BOOK1003",
        "title": "The Silent Patient",
        "author": "Alex Michaelides",
        "genre": "Mystery",
        "status": "Available",
        "total_copies": 2,
        "available_copies": 1,
    },
}


def lookup_book(book_id: str) -> dict[str, Any] | None:
    """Look up a book by its ID using mock library data.

    Args:
        book_id: The book ID to look up (e.g. "BOOK1001").

    Returns:
        The book details as a dict when found, otherwise None.

    Raises:
        ValueError: If the book ID is empty or not a valid string.

    Note:
        This is mock data for demonstration purposes and is not real data.
    """
    if not isinstance(book_id, str) or not book_id.strip():
        raise ValueError("book_id must be a non-empty string")

    return MOCK_BOOKS.get(book_id.strip().upper())


TOOL_DEFINITIONS: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "lookup_book",
            "description": (
                "Look up a book's details, title, author, genre, and library availability "
                "by its book ID (for example: BOOK1001, BOOK1002, BOOK1003)."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "book_id": {
                        "type": "string",
                        "description": "The unique book ID to look up (e.g. 'BOOK1001').",
                    }
                },
                "required": ["book_id"],
            },
        },
    }
]


def execute_tool(name: str, arguments: str) -> str:
    """Execute a registered book tool by name and return a JSON string result."""
    if name != "lookup_book":
        return json.dumps({"error": f"Unknown tool: {name}"})

    try:
        parsed_args = json.loads(arguments) if arguments else {}
        book_id = parsed_args.get("book_id", "")
        result = lookup_book(book_id)
        if result is None:
            return json.dumps({"found": False, "message": f"No book found for ID '{book_id}'."})
        return json.dumps({"found": True, "book": result})
    except (json.JSONDecodeError, ValueError) as exc:
        return json.dumps({"found": False, "error": str(exc)})