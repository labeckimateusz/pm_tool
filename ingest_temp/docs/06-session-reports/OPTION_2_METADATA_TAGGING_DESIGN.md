# Option 2: Metadata Tagging System - Design Document

**Date:** 2025-12-29
**Branch:** feature/nicegui-modernization
**Purpose:** Fix code leakage in user mode by filtering retrieved docs

---

## Problem Statement

**Current issue:** User mode queries retrieve IT mode documentation containing code, file paths, and technical details despite system prompt forbidding it.

**Example:** Query "jak zmienić algorytm?" returned:
```
1. Otwórz plik `liewood_wave_optimizer/data/converters.py`.
2. Znajdź funkcję `convert_layout_operations_to_main()`...
```

**Root cause:** RAG retrieval has no mode filtering - it returns ALL relevant docs regardless of mode.

---

## Solution Design

### 1. Metadata Schema

Add `mode` metadata to all ingested documents:

```python
metadata = {
    "mode": "user"  # or "it" or "both"
}
```

**Mode values:**
- `"user"`: UI-only documentation for operators (Polish user guides)
- `"it"`: Technical documentation with code (IT guides, architecture docs)
- `"both"`: General documentation suitable for both modes (FAQ, changelog)

**Default:** Documents without explicit metadata default to `"both"`

---

### 2. File-Level Metadata Mapping

**Auto-detect based on file path:**

| Path pattern | Mode | Rationale |
|--------------|------|-----------|
| `docs/04-user-guides/**` | `user` | Polish UI guides for operators |
| `docs/01-planning/**` | `it` | Architecture and planning docs |
| `docs/02-implementation/**` | `it` | Implementation details with code |
| `docs/03-it-guides/**` | `it` | Technical guides for IT staff |
| `docs/05-features/**` | `both` | Feature descriptions (mixed) |
| `docs/archive/**` | `it` | Old specs and technical docs |
| Default | `both` | General documentation |

---

### 3. Implementation Approach

#### A. Ingestion (scripts/data/ingest_knowledge.py)

**Current:**
```python
documents = SimpleDirectoryReader(
    input_dir=docs_root,
    recursive=True,
    file_extractor=file_extractor,
).load_data()
```

**New:**
```python
def add_mode_metadata(file_path: str) -> str:
    """Determine mode metadata based on file path."""
    if "04-user-guides" in file_path:
        return "user"
    elif any(x in file_path for x in ["01-planning", "02-implementation", "03-it-guides", "archive"]):
        return "it"
    else:
        return "both"

# After loading documents
for doc in documents:
    doc.metadata["mode"] = add_mode_metadata(doc.metadata.get("file_path", ""))
```

**Benefit:** No manual tagging required - automatic based on directory structure

---

#### B. Retrieval Filtering (app/services/ai_service.py)

**Current `_retrieve_docs_context()`:**
```python
def _retrieve_docs_context(self, query: str, mode: str, similarity_top_k: int = 2):
    # No mode filtering - returns all relevant docs
    return retriever.retrieve(query)[:similarity_top_k]
```

**New:**
```python
def _retrieve_docs_context(self, query: str, mode: str, similarity_top_k: int = 2):
    # Retrieve more docs than needed (for filtering)
    raw_results = retriever.retrieve(query)[:similarity_top_k * 3]

    # Filter by mode
    filtered_results = []
    for result in raw_results:
        doc_mode = result.node.metadata.get("mode", "both")
        if doc_mode == "both" or doc_mode == mode:
            filtered_results.append(result)

        if len(filtered_results) >= similarity_top_k:
            break

    return filtered_results
```

**Logic:**
1. Retrieve 3x more docs than needed (6 instead of 2)
2. Filter to only `mode="user"` or `mode="both"` docs (when in user mode)
3. Return top `similarity_top_k` filtered results

**Benefit:** Guarantees user mode never sees IT mode docs with code

---

### 4. Testing Strategy

**Test 1: Code leakage prevention**
```python
# Query that previously leaked code
query = "jak zmienić algorytm?"
response = ai_service.ask(query, mode="user")

# Should NOT contain:
assert ".py" not in response
assert "function" not in response.lower()
assert "line" not in response
```

**Test 2: IT mode still gets code docs**
```python
query = "how to change the algorithm implementation?"
response = ai_service.ask(query, mode="it")

# SHOULD contain technical details:
assert any(term in response for term in ["file", "function", "code"])
```

**Test 3: User mode gets Polish UI docs**
```python
query = "gdzie mogę ustawić wagę fali?"
response = ai_service.ask(query, mode="user")

# Should contain UI labels from user guides:
assert "Wave Planning" in response
assert "Max Weight" in response
assert "Save Configuration" in response
```

---

## Implementation Steps

### Step 1: Update Ingestion Script (30 min)
- Add `add_mode_metadata()` function to `scripts/data/ingest_knowledge.py`
- Apply metadata after loading docs
- Re-run ingestion to update Qdrant collection

### Step 2: Update Retrieval Logic (30 min)
- Modify `_retrieve_docs_context()` in `app/services/ai_service.py`
- Add mode filtering logic
- Increase raw retrieval from 2 to 6 docs

### Step 3: Test and Validate (60 min)
- Run code leakage test (Query 5: "jak zmienić algorytm?")
- Run full 10-query sample again
- Verify 0% code in user mode responses
- Ensure IT mode still works

### Step 4: Re-index Documentation (15 min)
- Run `python scripts/data/ingest_knowledge.py`
- Verify metadata applied correctly
- Check Qdrant collection has mode field

---

## Expected Impact

### Before Option 2:
- Code in user mode: 22% (2/9 queries)
- UI location accuracy: 78%
- Hallucinated elements: High

### After Option 2:
- Code in user mode: **0%** (target met)
- UI location accuracy: **>85%** (better retrieval)
- Hallucinated elements: **Reduced** (better context)

---

## Rollback Plan

If Option 2 causes issues:

```bash
# 1. Revert ai_service.py changes
git checkout HEAD~1 app/services/ai_service.py

# 2. Re-run ingestion without metadata
python scripts/data/ingest_knowledge.py

# 3. Restart services
docker-compose restart admin
```

**Time to rollback:** <5 minutes

---

## Future Enhancements

1. **Manual metadata overrides** - YAML frontmatter in markdown files
2. **Granular filtering** - Filter by topic (wave_planning, export, etc.)
3. **Hybrid retrieval** - Use mode metadata + keyword boosting
4. **Auto-tagging** - ML model to detect mode from content

---

**Status:** Design complete, ready for implementation
**Estimated implementation time:** 2.5 hours
**Risk level:** Low (easily reversible)
