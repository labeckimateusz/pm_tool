# RAG Baseline - Before LlamaIndex Removal

**Date**: 2026-01-03
**Branch**: feature/rag-phase1-simplify
**Commit**: 7358586
**User Reported Performance**: ~20s user mode (3b model)

---

## Current Architecture

The current RAG implementation relies heavily on **LlamaIndex** abstractions to manage the interaction between the Qdrant vector database and Ollama LLMs.

### LlamaIndex Components used
- **VectorStoreIndex**: The core abstraction used to wrap the vector store. Used in every retrieval call (`VectorStoreIndex.from_vector_store`).
- **QdrantVectorStore**: LlamaIndex wrapper around the official `qdrant-client`.
- **OllamaEmbedding**: Wrapper for generating embeddings via Ollama.
- **Ollama**: Wrapper for LLM interactions (`llama_index.llms.ollama`).
- **Settings**: Global state management (`Settings.embed_model`, `Settings.llm`).

### Data Flow

1.  **Ingestion (`scripts/data/ingest_knowledge.py`)**:
    -   Documents are loaded via `SimpleDirectoryReader`.
    -   `VectorStoreIndex.from_documents` chunks text and generates embeddings.
    -   Data is upserted to Qdrant via `QdrantVectorStore`.
    -   **Chunking**: Code configures `Settings.chunk_size = 800` (discrepancy with docs stating 400/500).

2.  **Retrieval (`app/services/ai_service.py`)**:
    -   User query is received.
    -   `QdrantVectorStore` is initialized with the Qdrant client.
    -   `VectorStoreIndex.from_vector_store` creates an index view.
    -   `index.as_retriever(similarity_top_k=...)` creates a retriever.
    -   `retriever.retrieve(query)` executes the vector search.
    -   Nodes are filtered by metadata (`mode="user"|"it"`).

3.  **Generation**:
    -   `_get_llm` configures `llama_index.llms.ollama.Ollama`.
    -   User Mode: Uses `llm.chat(messages)` with a manually constructed system prompt + RAG context.
    -   IT Mode: Uses `index.as_query_engine(...).query(query)` which uses LlamaIndex's internal prompt synthesis.

### Configuration

-   **Embedding Model**: `mxbai-embed-large`
-   **LLM (User)**: `qwen2.5-coder:3b-instruct` (configurable via `OLLAMA_LLM_MODEL_USER`)
-   **LLM (IT)**: `qwen2.5-coder:7b-instruct`
-   **Chunk Settings**: `chunk_size=800`, `chunk_overlap=100` (in `ingest_knowledge.py`)
-   **Retrieval**: `top_k=5` (User), `top_k=10` (IT)

---

## Performance Metrics

### User Mode
-   **Latency**: ~20 seconds (User Reported Baseline) / 11.6s (Optimized Best Case)
-   **Bottlenecks**:
    -   LlamaIndex abstraction overhead (initializing index on every request).
    -   LLM generation speed (CPU-only Ollama).
    -   Query translation step (adds latency).

### IT Mode
-   **Latency**: >60s (User Reported)
-   **Bottlenecks**:
    -   Uses 7b model on CPU.
    -   LlamaIndex Query Engine overhead (synthesis step).
    -   Hybrid search complexity.

### Retrieval
-   **Vector Search**: ~0.2s (Fast Qdrant response)

---

## Code Complexity

### Metrics (`app/services/ai_service.py`)
-   **Lines of Code**: 671
-   **Dependencies**: `llama-index-core`, `llama-index-vector-stores-qdrant`, `llama-index-embeddings-ollama`, `llama-index-llms-ollama`.
-   **Imports**: 13 import blocks, heavy reliance on external `llama_index` modules.

### Complexity Analysis
The current implementation suffers from **abstraction leakage**:
1.  **Index Initialization**: We re-create `VectorStoreIndex.from_vector_store` inside every request method (`_retrieve_docs_context`, `_get_query_engine`), which is inefficient.
2.  **Prompt Control**: In User Mode, we manually construct prompts (`_build_user_prompt`) but still pass them through LlamaIndex's `llm.chat`, adding a layer of wrapping that obscures the actual API call.
3.  **Ingestion Discrepancy**: The ingestion script uses LlamaIndex's default chunking (800) which contradicts the optimization documentation (400/500), possibly leading to the "batch size" panic issues reported previously.

---

## Proposed Simplification (Phase 1)

### What to Remove
-   `VectorStoreIndex` abstraction for retrieval.
-   `QdrantVectorStore` wrapper (use `QdrantClient` directly).
-   `llama_index.llms.ollama` (use `ollama` python client directly).
-   `llama_index.embeddings.ollama` (use `ollama` python client directly).

### What to Keep
-   Logic for filtering docs by mode.
-   Logic for query translation.
-   Logic for hybrid search (but refactored to use direct Qdrant API).

### Expected Benefits
1.  **Lower Latency**: Removing LlamaIndex initialization overhead per request.
2.  **Explicit Control**: Direct prompt construction without "black box" synthesis.
3.  **Reduced Dependencies**: Removing `llama-index-*` packages reduces virtual env size and complexity.
4.  **Clearer Logic**: "Retrieval" becomes a simple `client.search()` call; "Generation" becomes a simple `client.chat()` call.

---

## Recommendation

**✅ PROCEED** with Phase 1 Simplification.

The analysis confirms that LlamaIndex adds significant code complexity (671 lines) and abstraction overhead without providing proportionate value for this specific use case (simple RAG). The discrepancy in chunking configuration between code and docs further highlights the maintenance burden of the abstraction layer. Replacing it with direct `qdrant-client` and `ollama` calls matches the proposed "Phase 1" architecture and is expected to improve both maintainability and performance.
