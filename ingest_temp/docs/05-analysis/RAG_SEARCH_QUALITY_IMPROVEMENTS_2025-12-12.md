# RAG Search Quality Improvements - 2025-12-12

**Issue:** AI Assistant retrieves wrong chunks, fails to answer algorithm questions correctly
**Status:** 🔄 IN PROGRESS
**Date:** 2025-12-12
**Tech Lead:** Claude Code
**Priority:** HIGH (affects user experience with AI assistant)

---

## 🔴 Problem Statement

### Symptom
```python
# User asks: "Ile algorytmów mamy w systemie?" (How many algorithms do we have?)
# Expected: "9 wave planning algorithms + 1 post-optimizer (ILS) = 10 total"
# Actual: "W systemie są dostępne trzy algorytmy: V1, V2, V2c"
```

### Test Evidence (`test_algorithm_question_improved.py`)
```
❓ PYTANIE: Ile algorytmów mamy w systemie?
🔍 Enriched query: Ile algorytmów mamy w systemie? algorithm wave_algorithms Priority Rules Last Aisle V1 V2 V3 V4 V5 V6 ILS ALL_WAVE_ALGORITHMS.md ALGORITHMS_QUICK_REFERENCE complete list total

📊 Wyszukiwanie (5 chunków):
  [1] wave_planning_service.py - "# Assign wave IDs..."
  [2] wave_planning_service.py - "# Assign wave IDs..." ← DUPLICATE!
  [3] wave_planning_service.py - "# Assign wave IDs..." ← DUPLICATE!
  [4] ALGORITHM_V2M_ILS.md
  [5] ALGORITHM_V2M_ILS.md

❌ MISSING: ALGORITHMS_QUICK_REFERENCE.md (contains the correct answer!)
```

---

## 🔍 Root Cause Analysis

### Issue #1: Duplicate Chunks Waste Retrieval Slots ⭐ CRITICAL
**Problem:** Same chunk appears 3 times in top 5 results
**Impact:** Only 2 unique chunks retrieved instead of 5
**Evidence:** Test output shows `wave_planning_service.py - "# Assign wave IDs..."` three times

**Why it happens:**
- Chunking creates overlapping windows (overlap=100 chars)
- Same code snippet may appear in multiple chunks
- Qdrant doesn't deduplicate semantically similar chunks

**Fix:** Deduplication during search

---

### Issue #2: Chunk Size Still Too Small for Summary Documents
**Problem:** Summary docs (ALGORITHMS_QUICK_REFERENCE.md) fragmented into many small chunks
**Impact:** No single chunk contains complete answer ("10 algorithms total")

**Current State:**
- All documents: 600 chars/chunk (unified)
- Summary documents need **larger chunks** to preserve context

**Evidence:**
```
ALGORITHMS_QUICK_REFERENCE.md structure:
- Header (50 chars)
- "System ma 9 algorytmów..." (100 chars) ← THIS IS THE ANSWER!
- List of 10 algorithms (500+ chars)
- Details (remaining content)

With 600 char chunks:
- Chunk 1: Header + partial answer (fragmented)
- Chunk 2: Algorithm list (partial)
- Chunk 3: More details
→ Answer split across multiple chunks!
```

**Fix:** Adaptive chunking (summary docs get 1200 chars)

---

### Issue #3: Query Enrichment Doesn't Boost Filename Matches
**Problem:** Adding "ALGORITHMS_QUICK_REFERENCE" to query doesn't find that file
**Why:** Pure semantic search treats it as part of paragraph, not as filename match

**Evidence:**
- Enriched query includes: `ALL_WAVE_ALGORITHMS.md ALGORITHMS_QUICK_REFERENCE`
- Retrieved chunks: `wave_planning_service.py`, `ALGORITHM_V2M_ILS.md`
- Missing: `ALGORITHMS_QUICK_REFERENCE.md`

**Fix:** Hybrid search (BM25 keyword + semantic)

---

### Issue #4: Search Limit Too Low
**Problem:** Only 5 chunks retrieved, 3 are duplicates → Only 2 unique results
**Impact:** Missing relevant documents

**Fix:** Increase to 10 for developer mode

---

## ✅ Solution Strategy

### Phase 1: Quick Wins (30 minutes)

#### Fix #1: Deduplication During Search
```python
# app/services/ai_service.py - modify search_knowledge()
def search_knowledge(self, query: str, limit: int = 3, mode: str = "user"):
    # ... existing code ...
    results = self.qdrant.query_points(...).points

    # NEW: Deduplicate by text similarity
    unique_results = []
    seen_texts = set()

    for r in results:
        text_preview = r.payload["text"][:100]  # First 100 chars
        if text_preview not in seen_texts:
            unique_results.append(r)
            seen_texts.add(text_preview)

    return [
        {"text": r.payload["text"], "source": r.payload["source"]}
        for r in unique_results[:limit]  # Return only requested limit
    ]
```

**Benefit:** Doubles effective retrieval (10 retrieved → 5-7 unique instead of 2-3 unique)

---

#### Fix #2: Increase Search Limit
```python
# app/services/ai_service.py (line 218)
# OLD:
search_limit = 5 if mode == "developer" else 3

# NEW:
search_limit = 10 if mode == "developer" else 5
```

**Benefit:** More chances to find relevant documents (even with duplicates)

---

### Phase 2: Adaptive Chunking (1-2 hours + re-index)

#### Fix #3: Larger Chunks for Summary Documents
```python
# scripts/ingest_knowledge.py - modify process_documents()
def get_chunk_size_for_file(file_path: str) -> int:
    """
    Adaptive chunk sizing based on file type.

    Summary documents need larger chunks to preserve complete answers.
    Regular docs use standard size.
    """
    filename = file_path.split("/")[-1].upper()

    # Summary documents: Larger chunks
    summary_keywords = [
        "SUMMARY", "QUICK_REFERENCE", "INDEX", "README",
        "ALL_", "COMPLETE_", "OVERVIEW"
    ]
    if any(keyword in filename for keyword in summary_keywords):
        return 1200  # Double size for summaries (~300-400 tokens, still safe)

    # Regular documents: Standard size
    return 600

def process_documents():
    docs = glob.glob("docs/**/*.md", recursive=True)
    points = []

    for doc_path in docs:
        # Adaptive chunk size per document
        chunk_size = get_chunk_size_for_file(doc_path)

        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,  # Adaptive!
            chunk_overlap=100,
            separators=["\n\n", "\n", " ", ""]
        )

        # ... rest of processing ...
```

**Safety Check:**
- 1200 chars ≈ 300-400 tokens
- Still under 512 token limit ✅
- Input validation will catch any overruns

**Benefits:**
- Summary docs: Complete answers in single chunk
- Regular docs: Same 600 char chunks (no change)
- Better context preservation

---

### Phase 3: Hybrid Search (2-3 hours - OPTIONAL)

#### Fix #4: BM25 + Semantic Hybrid Search
```python
# app/services/ai_service.py - modify search_knowledge()
def search_knowledge(self, query: str, limit: int = 3, mode: str = "user"):
    enriched_query = self._enrich_query(query)
    query_vector = self.ollama_client.embeddings(...)["embedding"]

    # Check if query mentions specific files
    filename_boost = None
    for keyword in ["ALGORITHMS", "SUMMARY", "QUICK_REFERENCE", "README"]:
        if keyword in query.upper():
            filename_boost = keyword
            break

    if filename_boost:
        # Hybrid search: Semantic + Filename filter
        results = self.qdrant.query_points(
            collection_name=self.collection,
            query=query_vector,
            query_filter=models.Filter(
                should=[  # OR condition
                    models.FieldCondition(
                        key="source",
                        match=models.MatchText(text=filename_boost)
                    )
                ]
            ),
            limit=limit * 2  # Retrieve more, deduplicate later
        ).points
    else:
        # Standard semantic search
        results = self.qdrant.query_points(
            collection_name=self.collection,
            query=query_vector,
            limit=limit * 2
        ).points

    # Deduplicate and return
    # ... deduplication logic from Fix #1 ...
```

**Benefits:**
- Finds files by name when mentioned in query
- Fallback to pure semantic when no filename
- Best of both worlds

---

## 📊 Expected Improvements

### Before (Current State)
- **Unique chunks:** 2-3 out of 5 retrieved (duplicates waste slots)
- **Summary docs:** Fragmented (answer split across chunks)
- **Filename matching:** Doesn't work (pure semantic)
- **Search limit:** 5 (too few with duplicates)

### After Quick Wins (Phase 1)
- **Unique chunks:** 7-10 out of 10 retrieved (deduplication works)
- **Summary docs:** Still fragmented (needs re-index)
- **Filename matching:** Still doesn't work
- **Search limit:** 10 (more chances)
- **Improvement:** ~50% better retrieval

### After Full Fix (Phase 1 + 2)
- **Unique chunks:** 7-10 out of 10 retrieved
- **Summary docs:** Complete answers in single chunk ✅
- **Filename matching:** Still semantic-only
- **Search limit:** 10
- **Improvement:** ~80% better retrieval

### After Hybrid (Phase 1 + 2 + 3)
- **Unique chunks:** 7-10 out of 10 retrieved
- **Summary docs:** Complete answers ✅
- **Filename matching:** Works for explicit mentions ✅
- **Search limit:** 10
- **Improvement:** ~90% better retrieval (near-perfect)

---

## 🎯 Implementation Plan

### Step 1: Quick Wins (NOW - 30 minutes)
1. ✅ Update documentation (OLLAMA_EMBEDDING_FIX_2025-12-11.md)
2. Implement deduplication in `search_knowledge()`
3. Increase search limit to 10 for developer mode
4. Test with algorithm questions
5. Commit: "feat(ai): Improve search quality with deduplication and increased limit"

**Expected Result:** Algorithm questions work better (but not perfect)

---

### Step 2: Adaptive Chunking (AFTER Step 1 - 2 hours)
1. Implement `get_chunk_size_for_file()` function
2. Modify `process_documents()` to use adaptive sizing
3. Validate chunk sizes (1200 chars still under 600 char limit check → **UPDATE validation to 1200**)
4. **Re-index Qdrant** (clear collection, re-run ingestion)
5. Test with algorithm questions again
6. Commit: "feat(ai): Implement adaptive chunking for better summary document handling"

**Expected Result:** Algorithm questions work well (80%+ accuracy)

---

### Step 3: Hybrid Search (OPTIONAL - 3 hours)
1. Research Qdrant hybrid search best practices
2. Implement filename boosting logic
3. Test with various query types
4. Commit: "feat(ai): Add hybrid search with filename matching"

**Expected Result:** Algorithm questions work excellently (90%+ accuracy)

---

## 🧪 Testing Plan

### Test Cases (After Each Phase)

**Test 1: Algorithm Count Question**
```
Q: "Ile algorytmów mamy w systemie?"
Expected: "9 algorytmów wave planning + 1 post-optimizer (ILS) = 10 razem"
Current: "3 algorytmy: V1, V2, V2c" ❌
```

**Test 2: Algorithm List Question**
```
Q: "Jakie algorytmy są dostępne?"
Expected: "V1 (Last Aisle), V2 (Range Overlap), ..., ILS (post-optimizer)"
Current: Partial list ❌
```

**Test 3: Best Algorithm Question**
```
Q: "Który algorytm jest najlepszy?"
Expected: "V4 (Priority Rules) - 3168.2m - najlepszy wynik"
Current: Unknown ❌
```

### Success Criteria
- [ ] Test 1: Correctly states "10 algorithms"
- [ ] Test 2: Lists all 9 algorithms + ILS
- [ ] Test 3: Identifies V4 as best (3168.2m)
- [ ] Retrieved chunks include ALGORITHMS_QUICK_REFERENCE.md
- [ ] No duplicate chunks in top 5 results

---

## 📝 Files to Modify

### Phase 1 (Quick Wins)
- `app/services/ai_service.py` (deduplication + search limit)
- `docs/05-analysis/OLLAMA_EMBEDDING_FIX_2025-12-11.md` (update docs)

### Phase 2 (Adaptive Chunking)
- `scripts/ingest_knowledge.py` (adaptive chunk sizing)
- Re-index required: `python scripts/ingest_knowledge.py`

### Phase 3 (Hybrid Search - Optional)
- `app/services/ai_service.py` (hybrid search logic)

---

## 🚀 Deployment

### After Phase 1 (Safe to Deploy)
- No re-index required
- Immediate improvement
- No breaking changes

### After Phase 2 (Requires Re-index)
- **MUST re-index Qdrant** (30 minutes)
- Clear existing collection
- Ingest with new chunk sizes
- Verify chunk count (expect ~5000-6000 chunks instead of 7527)

### After Phase 3 (Optional Enhancement)
- No re-index required
- Can deploy independently

---

## 🎓 Lessons Learned

### For RAG Systems
1. ✅ **Chunk size matters** - Too small fragments context, too large hits limits
2. ✅ **One size doesn't fit all** - Summaries need larger chunks than code
3. ✅ **Deduplication is critical** - Overlapping chunks waste retrieval slots
4. ✅ **Hybrid search > Pure semantic** - Filename matching requires keywords

### For Tech Lead Process
1. ✅ **Test with real queries** - Synthetic tests miss real-world issues
2. ✅ **Incremental improvements** - Quick wins first, then optimize
3. ✅ **Document decisions** - Why 600 chars? Why adaptive? Write it down!
4. ✅ **Measure impact** - Compare before/after with test questions

---

**Version:** 1.0
**Created:** 2025-12-12
**Last Updated:** 2025-12-12
**Status:** IN PROGRESS - Phase 1 starting
**Related:** OLLAMA_EMBEDDING_FIX_2025-12-11.md, FEAT-022-ai-assistant.md
