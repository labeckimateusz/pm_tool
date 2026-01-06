# Hybrid Code Search

This project supports hybrid codebase search for the chatbot:

1) Lexical search (fast, deterministic) using `rg` with a `git grep` fallback.
2) Vector search over Qdrant collection `code_base` (enabled by default).

## Lexical Search (Default)

Lexical search runs against repo files with strict safety and limits:

- Search is confined to the repo root (`CODE_SEARCH_ROOT`).
- Path traversal and absolute paths are rejected.
- Hard caps: `max_hits <= 50`, snippet length <= 120 lines.
- Max file size for snippets: 1 MB.

Default include extensions:
`.py,.js,.ts,.tsx,.sql,.sh,.yaml,.yml,.md`

Default exclude directories:
`.git,.venv,node_modules,data/qdrant_storage,qdrant_storage,storage,dist,build,cache,tmp`

You can tune these with environment variables:

```bash
export CODE_SEARCH_INCLUDE=".py,.js,.ts"
export CODE_SEARCH_EXCLUDE_DIRS=".git,.venv,node_modules,tmp"
```

CLI usage:

```bash
python scripts/code_search_tool.py --query "vector_store" --top 20
```

## Vector Search

Vector code search is enabled by default. Disable it by setting:

```bash
export ENABLE_CODE_VECTOR=0
```

Enable explicitly by setting:

```bash
export ENABLE_CODE_VECTOR=1
```

Then ingest code into `code_base`:

```bash
python scripts/ingest_codebase.py
```

Vector search uses the same embedding model as docs (`mxbai-embed-large`) but keeps a separate collection.

## Safety and Limits

- Default search uses fixed-string mode (`rg -F`).
- Regex search is disabled by default; enable with `CODE_SEARCH_REGEX=1` (max 200 chars).
- Subprocess timeout: 2 seconds.
- Hard caps: `max_hits` <= 50, `max_snippets` <= 8, snippet lines <= 120, max file size 1 MB.
- Path traversal is blocked (absolute paths and `..` are rejected, symlink escapes blocked).
- Vector code search is enabled unless `ENABLE_CODE_VECTOR=0`.

## API-only mode

Run FastAPI without NiceGUI:

```bash
export ENABLE_UI=0
uvicorn app.main:app --host 127.0.0.1 --port 8080 --log-level debug
```

Enable UI explicitly:

```bash
export ENABLE_UI=1
```

## LLM Response Contract (IT Mode)

Responses in IT mode are structured:

```
## Answer
<concise explanation / guidance>

## Code References
- path:line_start-line_end
  snippet
- (max 5 entries)

## Documentation References
- doc title or path
- (max 5 entries)

## Notes (optional)
- assumptions
- caveats
```

## LLM Profiles for IT Mode

IT mode uses a fast model by default to avoid long CPU stalls:

```bash
export IT_MODE_LLM_PROFILE=fast   # default
export IT_MODE_LLM_PROFILE=deep
```

Defaults:
- `OLLAMA_LLM_MODEL_FAST=qwen2.5-coder:3b-instruct`
- `OLLAMA_LLM_MODEL_DEEP=qwen2.5-coder:7b-instruct`
- `OLLAMA_LLM_TIMEOUT_FAST=45`
- `OLLAMA_LLM_TIMEOUT_DEEP=120`
- `OLLAMA_LLM_NUM_PREDICT_FAST=384`
- `OLLAMA_LLM_NUM_PREDICT_DEEP=768`

CPU recommendation: keep `fast` profile for local CPU-only runs.

## CLI Smoke Test (IT Mode)

Fast profile:

```bash
export IT_MODE_LLM_PROFILE=fast
python scripts/it_mode_smoke.py
```

Optional deep profile:

```bash
export IT_SMOKE_RUN_DEEP=1
python scripts/it_mode_smoke.py
```

## Performance Notes

- Lexical search is fast and should return in < 1s for typical queries.
- Vector search is enabled by default; disable with `ENABLE_CODE_VECTOR=0`.
