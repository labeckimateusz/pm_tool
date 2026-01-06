# Repository Guidelines

## Project Structure & Module Organization
- `PM_transcription_app.py` is the Streamlit entry point and main UI workflow.
- `chat_models_local.py`, `rag_engine.py`, and `db_handler.py` hold the local chat, RAG, and DuckDB persistence layers.
- `batch_ingest.py` ingests documents from `ingest_temp/docs` into the local database.
- `app_config.json` stores user configuration (model path, toggles); `pm_tool.duckdb` is the local DuckDB file.
- `requirements.txt` defines Python dependencies; `ingest_temp/` contains staged documents for ingestion.

## Build, Test, and Development Commands
- `pip install -r requirements.txt` installs Python dependencies.
- `streamlit run PM_transcription_app.py` launches the local UI at `http://localhost:8501`.
- `python batch_ingest.py` processes `ingest_temp/docs` into the DuckDB store.
- `python build_section_index.py --docs-root ingest_temp/docs --output data/section_index.jsonl` builds the section metadata index.
- `python query_section_index.py --query "routing algorithm" --top-k 3 --open` inspects routing results.
- `pytest` runs the automated test suite in `tests/`.
- Ensure FFmpeg is installed before running audio workflows.

## Coding Style & Naming Conventions
- Use 4-space indentation and PEP 8 conventions.
- Prefer `snake_case` for functions/variables and `UPPER_CASE` for constants.
- Keep Streamlit UI sections cohesive (group related controls together).
- Update `requirements.txt` and the README if you add dependencies or new setup steps.

## Testing Guidelines
- Tests live in `tests/` and use `pytest`; name files `test_*.py`.
- Prefer unit tests that avoid downloading models or calling external services.
- Manually validate UI changes by running the app and processing a small audio/doc sample.

## Commit & Pull Request Guidelines
- Git history shows only the initial commit; there is no enforced commit format yet.
- Use concise, imperative summaries (e.g., "Add document ingestion log output").
- PRs should include a short description, manual test notes, and screenshots for UI changes.

## Security & Configuration Tips
- Keep large model files and audio out of git; store them in `models/` or a custom path via `app_config.json`.
- The app is intended to run locally; document any new network-dependent features explicitly.
