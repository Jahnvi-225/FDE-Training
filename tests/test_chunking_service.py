import pytest
from src.services.chunking_service import EXPERIMENT_CONFIGS, chunk_text


def test_chunk_text_empty_returns_empty():
    assert chunk_text("", chunk_size=100, chunk_overlap=20) == []
    assert chunk_text("   ", chunk_size=100, chunk_overlap=20) == []


def test_chunk_text_invalid_params_raise():
    with pytest.raises(ValueError):
        chunk_text("hello world", chunk_size=0, chunk_overlap=0)
    with pytest.raises(ValueError):
        chunk_text("hello world", chunk_size=10, chunk_overlap=-1)
    with pytest.raises(ValueError):
        chunk_text("hello world", chunk_size=10, chunk_overlap=10)


def test_chunk_text_produces_overlapping_chunks():
    text = " ".join(f"word{i}" for i in range(60))
    chunks = chunk_text(text, chunk_size=20, chunk_overlap=5)
    assert len(chunks) > 1
    assert chunks[0].chunk_index == 0
    assert chunks[0].start_token == 0
    assert chunks[0].token_count <= 20
    assert chunks[1].start_token == 15


def test_experiment_configs_present():
    assert len(EXPERIMENT_CONFIGS) == 3
    assert EXPERIMENT_CONFIGS[0] == {"chunk_size": 300, "chunk_overlap": 50}
