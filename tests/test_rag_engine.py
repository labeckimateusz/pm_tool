import numpy as np

import rag_engine


class DummyModel:
    def encode(self, input_value, convert_to_tensor=False, show_progress_bar=False):
        if isinstance(input_value, str):
            return np.array([1.0, 0.0], dtype=np.float32)
        return np.array([[1.0, 0.0] for _ in input_value], dtype=np.float32)

    def to(self, device):
        return self


def test_chunk_text_splits():
    engine = rag_engine.RAGEngine.__new__(rag_engine.RAGEngine)
    text = ("alpha beta " * 30).strip()

    chunks = engine.chunk_text(text, chunk_size=50, chunk_overlap=10)

    assert len(chunks) > 1
    assert all(chunks)
    assert all(len(chunk) <= 50 for chunk in chunks)


def test_find_relevant_chunks_ranks():
    engine = rag_engine.RAGEngine.__new__(rag_engine.RAGEngine)
    engine.model = DummyModel()
    chunk_data = [
        {"content": "first", "embedding": np.array([1.0, 0.0], dtype=np.float32)},
        {"content": "second", "embedding": np.array([0.0, 1.0], dtype=np.float32)},
    ]

    results = engine.find_relevant_chunks("query", chunk_data, top_k=1)

    assert results
    assert results[0]["content"] == "first"
    assert results[0]["score"] > 0.9
