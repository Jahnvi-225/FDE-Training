import json
import pytest
from src.data.books_tool import TOOL_DEFINITIONS, execute_tool, lookup_book


def test_tool_definitions_schema():
    assert len(TOOL_DEFINITIONS) == 1
    tool = TOOL_DEFINITIONS[0]
    assert tool["type"] == "function"
    assert tool["function"]["name"] == "lookup_book"
    assert "book_id" in tool["function"]["parameters"]["properties"]


def test_lookup_book_found_case_insensitive():
    book = lookup_book("  book1001 ")
    assert book is not None
    assert book["title"] == "Atomic Habits"
    assert book["available_copies"] == 3


def test_lookup_book_not_found():
    assert lookup_book("BOOK9999") is None


def test_lookup_book_invalid_input():
    with pytest.raises(ValueError):
        lookup_book("   ")


def test_execute_tool_found():
    res = json.loads(execute_tool("lookup_book", '{"book_id": "BOOK1002"}'))
    assert res["found"] is True
    assert res["book"]["title"] == "The Hobbit"
    assert res["book"]["status"] == "Borrowed"


def test_execute_tool_not_found():
    res = json.loads(execute_tool("lookup_book", '{"book_id": "BOOK0000"}'))
    assert res["found"] is False


def test_execute_tool_unknown_tool():
    res = json.loads(execute_tool("unknown_fn", "{}"))
    assert "error" in res


def test_execute_tool_invalid_json():
    res = json.loads(execute_tool("lookup_book", "{bad json"))
    assert res["found"] is False
    assert "error" in res
