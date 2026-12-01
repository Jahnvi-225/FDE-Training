import pytest
from src.services.search_service import SearchService


def test_search_by_keyword_matches_content():
    res = SearchService.search_by_keyword("fantasy")
    assert res.keyword == "fantasy"
    assert res.total_results >= 1
    assert any("fantasy" in doc.content.lower() for doc in res.results)


def test_search_by_keyword_case_insensitive_and_trimmed():
    res = SearchService.search_by_keyword("  PYTHON  ")
    assert res.keyword == "PYTHON"
    assert res.total_results >= 1
    assert any("python" in doc.content.lower() for doc in res.results)


def test_search_by_keyword_matches_metadata():
    res = SearchService.search_by_keyword("book_recommendations")
    assert res.total_results >= 1
    assert all(doc.metadata.get("category") == "book_recommendations" for doc in res.results)


def test_search_by_keyword_no_matches():
    res = SearchService.search_by_keyword("xyznonexistent123")
    assert res.total_results == 0
    assert res.results == []


def test_search_by_keyword_blank_raises():
    with pytest.raises(ValueError):
        SearchService.search_by_keyword("   ")
