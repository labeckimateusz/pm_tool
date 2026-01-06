import numpy as np
import pytest

import db_handler


def _require_duckdb():
    if not db_handler.DUCKDB_AVAILABLE:
        pytest.skip("duckdb not installed")


def _setup_db(tmp_path, monkeypatch):
    monkeypatch.setattr(db_handler, "DB_FILE", str(tmp_path / "test.duckdb"))
    return db_handler.DBHandler(enabled=True)


def test_save_and_fetch_transcription(tmp_path, monkeypatch):
    _require_duckdb()
    db = _setup_db(tmp_path, monkeypatch)

    trans_id = db.save_transcription("file.txt", "hello", "audio", tags="tag")
    assert trans_id

    content, filename = db.get_transcription_content(trans_id)
    assert content == "hello"
    assert filename == "file.txt"

    df = db.get_all_transcriptions()
    assert not df.empty
    assert int(df.iloc[0]["id"]) == trans_id
    assert db.delete_transcription(trans_id) is True


def test_save_and_fetch_chunks(tmp_path, monkeypatch):
    _require_duckdb()
    db = _setup_db(tmp_path, monkeypatch)

    trans_id = db.save_transcription("file.txt", "hello", "document", tags="")
    chunks = ["first chunk", "second chunk"]
    embeddings = [
        np.array([0.1, 0.2, 0.3], dtype=np.float32),
        np.array([0.4, 0.5, 0.6], dtype=np.float32),
    ]

    assert db.save_chunks(trans_id, chunks, embeddings) is True
    chunk_data = db.get_transcription_chunks(trans_id)

    assert len(chunk_data) == 2
    assert chunk_data[0]["content"] == "first chunk"
    np.testing.assert_allclose(chunk_data[0]["embedding"], embeddings[0])
