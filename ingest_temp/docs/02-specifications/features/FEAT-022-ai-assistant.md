# FEAT-022: AI Assistant with RAG (Retrieval-Augmented Generation)

**Status:** 🚧 IN_PROGRESS (Phase 1 simplification)
**Priority:** Medium
**Created:** 2025-12-11 (by Gemini)
**Fixed:** 2025-12-11 (by Tech Lead)
**Owner:** Tech Lead Agent

---

## 📋 Overview

AI-powered assistant integrated into Admin UI that can answer questions about the codebase, documentation, algorithms, and troubleshooting using Retrieval-Augmented Generation (RAG).

**Technology Stack:**
- **Vector Database:** Qdrant (semantic search)
- **LLM Server:** Ollama (local inference)
- **Embedding Model:** mxbai-embed-large
- **Chat Models:** Configurable per mode (User / IT) via Settings

**Architecture Pattern:** RAG (Retrieval-Augmented Generation)

---

## 🎯 Business Value

### User Personas

**Primary User:** Warehouse IT Administrators
- **Need:** Quick answers to technical questions
- **Use Cases:**
  - "How does the distance matrix work?"
  - "Why is my route invalid?"
  - "What algorithm should I use for B2B waves?"
  - "How to configure location exceptions?"

**Secondary User:** Developers (future)
- **Need:** Code exploration and documentation lookup
- **Use Cases:**
  - "Where is CARDINAL_NR preserved?"
  - "Show me how to create a new wave algorithm"

### Benefits

- ✅ **24/7 availability** (no waiting for support)
- ✅ **Fast responses** (depends on selected model and limits)
- ✅ **Privacy-first** (no external API calls, all local)
- ✅ **Zero cost** (self-hosted, no API fees)
- ✅ **Context-aware** (uses actual project code and docs)

---

## 🏗️ Architecture

### High-Level Flow

```
User Question
    ↓
AIService.ask()
    ↓
1. Generate Query Embedding (Ollama: mxbai-embed-large)
    ↓
2. Vector Search (Qdrant: top 4 relevant chunks)
    ↓
3. Build Context Prompt (RAG: retrieved docs + question)
    ↓
4. Generate Answer (Ollama: selected model)
    ↓
Response to User
```

### Components

#### 1. Knowledge Ingestion (Offline)

**Scripts:** `scripts/data/ingest_knowledge.py` (docs), `scripts/ingest_codebase.py` (code)

**Process:**
1. Read documentation (`docs/` and selected roots)
2. Read codebase (optional; `ENABLE_CODE_VECTOR=1` to include)
3. Chunk content (manual word-based chunking for docs; CodeParser for Python)
4. Generate embeddings (Ollama: mxbai-embed-large via HTTP)
5. Store in Qdrant vector database (direct qdrant-client upserts)

**Chunking Strategy:**
- **Documentation:** 400 chars (user), 500 chars (IT), overlap 100 chars
- **Code:** CodeParser structural chunks for Python (functions/classes)

**Notes:**
- Docs and code are indexed into separate collections (`docs`, `code_base`).
- Docs reindex uses `DOCS_ROOT` to target a specific folder.

#### 2. AI Service (Runtime)

**Module:** `app/services/ai_service.py`

**Capabilities:**
- `search_knowledge(query)` - Vector search in Qdrant (docs collection)
- `ask(query, ...)` - RAG-based Q&A with optional code context
- `reindex()` / `reindex_code()` - Trigger docs/code ingestion

**Model Routing:**
- **User mode**: primary/secondary models configured in Settings
- **IT mode**: primary/secondary models configured in Settings

**Context Construction:**
```python
context_items = search_knowledge(query)  # Top 4 chunks
context_str = format_as_markdown(context_items)

prompt = f"""
Context:
{context_str}

Question: {query}
"""
```

#### 3. UI Integration

**Routes:** `/chat` and `/settings`

**Features:**
- Chat interface (NiceGUI)
- Model selector limited to saved models per mode
- LLM Config tab (models + per-model limits)
- Vector database tab (reindex docs/code, cleanup collections, live logs)

---

## 🐳 Docker Configuration

### Services

**docker-compose.yml:**

```yaml
services:
  # Vector Database
  qdrant:
    image: qdrant/qdrant:latest
    ports:
      - "6333:6333"
    volumes:
      - ./data/qdrant_storage:/qdrant/storage

  # AI Model Server (CPU Mode)
  ollama:
    image: ollama/ollama:latest
    ports:
      - "11435:11434"  # Host:Container
    volumes:
      - ollama_models:/root/.ollama

  # Admin UI (includes AI assistant)
  admin:
    environment:
      - OLLAMA_HOST=http://ollama:11434
      - QDRANT_URL=http://qdrant:6333
```

### Environment Detection

**Smart Defaults (app/services/ai_service.py):**

```python
# Automatically detects Docker vs Local Dev
if os.path.exists("/.dockerenv"):
    # Inside Docker container
    ollama_host = "http://ollama:11434"
    qdrant_url = "http://qdrant:6333"
else:
    # Local development (hitting Docker mapped ports)
    ollama_host = "http://localhost:11435"
    qdrant_url = "http://localhost:6333"
```

---

## ⚙️ Configuration

### Embedding Model

**Model:** `mxbai-embed-large`
- **Distance:** Cosine similarity

**Why This Model:**
- Open source (Apache 2.0 license)
- Optimized for semantic search
- Good balance of quality and speed
- Works in CPU mode

### Chat Models

Models are selected in Settings (LLM Config) per mode. Defaults are stored in:
`config/ai_assistant_config.json`.

**Config Root Override:**
- `CONFIG_ROOT` can be set to point to an alternate config directory.

**Model Pull Commands:**
```bash
docker exec picker_ollama ollama pull mxbai-embed-large
docker exec picker_ollama ollama pull qwen2.5-coder:3b
docker exec picker_ollama ollama pull qwen2.5-coder:7b
```

### Qdrant Collections

- `docs` for documentation
- `code_base` for source code

---

## 🔧 Implementation Details

### Chunking and Batching Controls

Chunk sizes and batching are handled by the ingestion scripts:
- `scripts/data/ingest_knowledge.py` for docs (manual chunking + Qdrant upsert)
- `scripts/ingest_codebase.py` for code (line windows + AST chunks)

Tune via env vars (batch size, include/exclude) when running ingestion.

**Reindex/Embedding Env Vars (current):**
- `OLLAMA_EMBED_TIMEOUT` (seconds, default 300)
- `INGESTION_BATCH_SIZE` (docs embed batch size, default 32)
- `INGESTION_UPSERT_BATCH` (docs upsert batch size, default 32)
- `INGEST_USER_CHUNK_SIZE` (user chunk size, default 400)
- `INGEST_IT_CHUNK_SIZE` (IT chunk size, default 500)
- `INGEST_CHUNK_OVERLAP` (char overlap, default 100)
- `REINDEX_CLEAR_COLLECTION` (`1` to drop and recreate collection)
- `ENABLE_CODE_VECTOR` (`1` to include code chunks in ingest_knowledge.py)

---

## 📊 Performance

### Ingestion Time

**Expected:**
- Varies by corpus size and chosen roots
- Expect minutes on CPU for medium-sized repos

**Factors:**
- CPU speed (Ryzen 9 7900X: fast)
- Chunk count (smaller chunks = more chunks)
- Network latency (Docker internal: negligible)

### Query Time

**Vector Search:**
- Qdrant search: <50ms (HNSW index)
- Top 4 results: ~10ms

**Answer Generation:**
- Depends on chosen model and limits (max tokens, context window)

**Total Response Time:**
- Depends on model, limits, and retrieval settings

### Storage

**Qdrant:**
- Storage depends on corpus size and embedding dimensions

**Ollama Models:**
- mxbai-embed-large: ~2 GB
- qwen2.5-coder:3b: ~2 GB
- qwen2.5-coder:7b: ~5 GB

---

## 🧪 Testing

## ⚠️ Known Issues

- Reindex can time out on slow embeddings; adjust `OLLAMA_EMBED_TIMEOUT`.

### Unit Tests (TODO)

**Test Coverage Target:** 80%

**Test Files:**
- `tests/test_ai_service.py` (AIService class)
- `tests/test_ingest_knowledge.py` (Ingestion script)
- `tests/test_ingest_codebase_git.py` (codebase ingest git fallback)
- `tests/test_settings_page_paths.py` (reindex path resolution)

**Test Scenarios:**
- [x] Chunk size validation (600 char limit)
- [x] Batch size panic detection
- [ ] Vector search returns relevant results
- [ ] RAG prompt construction
- [ ] Model routing (primary/secondary per mode)
- [ ] Error handling (Ollama down, Qdrant down)

### Integration Tests (TODO)

**Scenarios:**
- [ ] Full ingestion pipeline (docs + code)
- [ ] End-to-end Q&A (question → answer)
- [ ] Re-indexing (incremental update)
- [ ] Container restart (persistence)

### Manual Testing

**Checklist:**
- [x] Docker containers running (ollama, qdrant, admin)
- [ ] Ingestion completes without crashes
- [ ] Qdrant contains ~1500-2000 vectors
- [ ] Ask simple question (primary model)
- [ ] Ask complex question (secondary model)
- [ ] Re-index docs and code (Settings -> Vector database)
- [ ] Source attribution shown in UI

---

## 🚀 Deployment

### Initial Setup

**1. Start Docker Containers:**
```bash
docker-compose up -d
```

**2. Pull Ollama Models:**
```bash
docker exec picker_ollama ollama pull mxbai-embed-large
docker exec picker_ollama ollama pull qwen2.5-coder:3b
docker exec picker_ollama ollama pull qwen2.5-coder:7b
```

**3. Run Knowledge Ingestion:**
```bash
python scripts/data/ingest_knowledge.py
ENABLE_CODE_VECTOR=1 python scripts/ingest_codebase.py
```

**Expected Output:**
```
Ingesting to collection: 'docs'
Ingesting code into collection: code_base
Codebase ingestion complete.
```

**4. Verify in Admin UI:**
- Navigate to "/chat"
- Ask test question: "What is the distance matrix?"
- Should receive coherent answer

### Maintenance

**Re-Index Knowledge (Weekly/Monthly):**
- When documentation updated
- When significant code changes
- Via UI button: "Re-Index Knowledge"

**Monitor:**
- Qdrant storage size (`data/qdrant_storage/`)
- Ollama model disk usage (~7 GB)
- Query latency (should be <2s)

---

## 🐛 Known Issues

### Fixed Issues

✅ **Ollama Embedding Crash (2025-12-11)**
- **Issue:** `panic: unable to fit entire input in a batch`
- **Root Cause:** Chunk size (800/1500) exceeded 512 token batch limit
- **Fix:** Reduced chunk sizes to 400/500 chars
- **Status:** FIXED
- **Doc:** `OLLAMA_EMBEDDING_FIX_2025-12-11.md`

### Open Issues

⚠️ **Context Size Warning**
- **Warning:** `requested context size too large for model (num_ctx=8192 n_ctx_train=2048)`
- **Impact:** Minor (model still works, just uses 2048 context)
- **Fix:** Configure `num_ctx=2048` in Ollama API calls
- **Priority:** Low

⚠️ **No GPU Acceleration**
- **Status:** Ollama running in CPU mode
- **Impact:** Slower embeddings (~0.5s vs ~0.05s)
- **Fix:** Enable GPU via Docker (requires NVIDIA runtime)
- **Priority:** Low (current speed acceptable)

---

## 🔮 Future Enhancements

### Phase 2: Advanced Features

**Conversation History:**
- Multi-turn chat (track context)
- Follow-up questions
- Clarifications

**Source Attribution:**
- Show which docs/code were used
- Click to jump to source
- Confidence scores

**Query Expansion:**
- Suggest related questions
- Auto-complete queries
- Query refinement

### Phase 3: Production Hardening

**Monitoring:**
- Query latency metrics
- Model accuracy tracking
- User feedback collection

**Optimization:**
- GPU acceleration (10× faster)
- Model fine-tuning (project-specific)
- Caching frequent queries

**Security:**
- Rate limiting (prevent abuse)
- Input sanitization (prevent injection)
- Audit logging (track usage)

---

## 📚 Related Documents

- **Fix Analysis:** `docs/05-analysis/OLLAMA_EMBEDDING_FIX_2025-12-11.md`
- **Feature Registry:** `FEATURE_REGISTRY_DONE.md` / `FEATURE_REGISTRY_INPROGRESS.md` (FEAT-022)
- **Original Plan:** FEAT-015 (different architecture, not implemented)

---

## 📝 Change Log

### 2025-12-28: Performance Optimization (CRITICAL FIX)
- **FIXED:** User mode response time reduced from 30.5s to 11.6s (62% faster, 2.6× speedup)
- **REMOVED:** Hardcoded query expansion (ineffective keyword injection)
- **ADDED:** LLM-based query translation (Polish → English, 3s timeout with fallback)
- **OPTIMIZED:** Context window: 2048 → 512 (75% reduction)
- **OPTIMIZED:** Max tokens: 256 → 100 (61% reduction)
- **OPTIMIZED:** Similarity top-k: 3 → 1 (retrieve only best match)
- **OPTIMIZED:** Prompt size reduced by 70% (minimal instructions)
- **OPTIMIZED:** Doc truncation to 500 chars max
- **ENFORCED:** Strict 12s timeout for user mode (prevents indefinite waits)
- **ENABLED:** Streaming for user mode (better perceived performance)
- **FIXED:** Code search API updated to new Qdrant client (`query_points()`)
- **STATUS:** User mode ✅ MEETS <15s TARGET | IT mode ⚠️ still slow (Ollama server limitation)
- **REPORT:** `docs/06-session-reports/AI_ASSISTANT_PERFORMANCE_FIX_2025-12-28.md`

### 2025-12-27: User Query Precision (DEPRECATED)
- **Added:** Query expansion for Polish weight/wave terms (replaced 2025-12-28 with LLM translation)
- **Changed:** Default user model to `qwen2.5-coder:3b-instruct` for faster responses

### 2025-12-27: Chat Send Reliability
- **Fixed:** Async send handlers for chat input/button to ensure responses render

### 2025-12-27: Reindexing Hardening
- **Added:** Reindex path fallback (project/docs/code roots)
- **Added:** Codebase reindex batching + retries + explicit collection create
- **Added:** Log file support (`REINDEX_LOG_PATH`)
- **Added:** Embed timeout control (`OLLAMA_EMBED_TIMEOUT`)
- **Added:** Tests for path resolution + git fallback

### 2025-12-11: Critical Fix Applied
- **Fixed:** Ollama embedding crash
- **Changed:** Chunk sizes 800/1500 → 400/500
- **Added:** Input validation (600 char limit)
- **Added:** Batch size panic detection
- **Status:** IN_PROGRESS → TESTING PENDING

### 2025-12-11: Feature Implemented (by Gemini)
- **Added:** AI service, ingestion script, UI tab
- **Added:** Docker containers (Ollama, Qdrant)
- **Status:** BROKEN (embedding crashes)

---

**Version:** 1.0
**Created:** 2025-12-11
**Last Updated:** 2025-12-27
**Status:** IN_PROGRESS (fix applied, testing pending)
**Owner:** Tech Lead Agent
