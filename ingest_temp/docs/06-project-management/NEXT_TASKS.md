# Next Tasks

## AI Assistant Indexing

- Reindex docs collection `docs` after hours to refresh Qdrant.
  - Command: `PYTHONPATH=. python scripts/data/ingest_knowledge.py`
- Reindex code collection `code_base` after hours (long-running).
  - Command: `PYTHONPATH=. ENABLE_CODE_VECTOR=1 python scripts/ingest_codebase.py`

