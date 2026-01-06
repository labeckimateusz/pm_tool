# AI Assistant Performance Analysis Report

**Date:** 2025-12-28
**Branch:** feature/nicegui-modernization
**Issue:** AI Assistant responses too slow (>15s target for user mode)
**Test Queries:**
- User mode: "gdzie mogę ustawić limity wagi dla fali?"
- IT mode: "gdzie ustawione sa wielkości chunk podczas ingestion do bazy wektorowej?"

---

## Executive Summary

🔴 **CRITICAL PERFORMANCE ISSUE CONFIRMED**

- **User Mode:** 30.5s response time (2× the 15s target)
- **Root Cause:** LLM generation timeout, not retrieval
- **Retrieval Performance:** ✅ EXCELLENT (~0.2s)
- **LLM Performance:** ❌ CRITICAL (>30s, timed out)

**Immediate Action Required:** Enforce strict timeouts and optimize LLM parameters.

---

## Test Results

### Test 1: User Mode - Weight Configuration Query

**Configuration:**
- Query: "gdzie mogę ustawić limity wagi dla fali?"
- Mode: user
- Model: qwen2.5-coder:3b-instruct
- Max Tokens: 256
- Context Window: 2048
- Similarity Top-K: 3
- Timeout: 30s

**Results:**
| Stage | Time | Status |
|-------|------|--------|
| Total | 30.465s | ❌ TIMEOUT |
| Response | "❌ AI Error: timed out" | ❌ FAILED |

**Analysis:**
- Query exceeded 30s timeout
- LLM generation did not complete
- User received error message instead of answer

---

### Test 2: IT Mode Tests

**Test 2A: IT Mode with 3b Model**
- Status: ❌ FAILED
- Error: `'QdrantClient' object has no attribute 'search'`
- Time until failure: 0.287s
- Issue: Code search API version mismatch

**Test 2B: IT Mode with 7b Model**
- Status: ❌ FAILED
- Error: Same as Test 2A
- Time until failure: 0.173s

---

## Detailed Retrieval Benchmarks

### User Mode Retrieval Breakdown

| Stage | Time | Percentage |
|-------|------|------------|
| Query Augmentation (hardcoded) | 0.000s | ~0% |
| Vector Search (Qdrant) | 0.188s | ~95% |
| Prompt Building | 0.000s | ~0% |
| **TOTAL RETRIEVAL** | **0.188s** | **100%** |

**Retrieved:**
- 5 documentation chunks
- Prompt length: 10,007 chars

**Hardcoded Query Expansion:**
- Original: "gdzie mogę ustawić limity wagi dla fali?"
- Augmented: "gdzie mogę ustawić limity wagi dla fali? max_weight_kg max_weight_b2c_kg max_weight_b2b_kg wave constraints wave planning configuration snapshot"

---

### IT Mode Retrieval Breakdown

| Stage | Time | Percentage |
|-------|------|------------|
| Vector Search (Qdrant docs) | 0.085s | 100% |
| Code Search | N/A | ERROR |
| **TOTAL RETRIEVAL** | **0.085s** | **100%** |

**Retrieved:**
- 8 documentation chunks
- Code search failed (API issue)

---

## Performance Analysis

### Time Budget Breakdown (User Mode)

**Target: <15s**

| Stage | Current | Target | Status |
|-------|---------|--------|--------|
| Query Translation | 0s (none) | 5s | ⚠️ NOT IMPLEMENTED |
| Vector Retrieval | 0.2s | 0.5s | ✅ EXCELLENT |
| LLM Generation | >30s | 10s | ❌ CRITICAL |
| **TOTAL** | **>30s** | **15s** | **❌ 2× OVER BUDGET** |

### Root Causes Identified

#### 1. **No Timeout Enforcement** (CRITICAL)
- **Issue:** User mode defaults to 300s timeout
- **Location:** `app/services/ai_service.py:91`
- **Current:** `request_timeout=request_timeout or 300.0`
- **Required:** Hard limit of 15s for user mode
- **Impact:** User waits indefinitely for slow responses

#### 2. **LLM Generation Too Slow** (CRITICAL)
- **Issue:** 3b model taking >30s for simple query
- **Model:** qwen2.5-coder:3b-instruct
- **Tokens:** 256 max (reasonable)
- **Context:** 2048 (reasonable)
- **Possible Causes:**
  - Ollama server overloaded
  - Model not optimized
  - CPU inference too slow
  - Network latency (Docker internal)

#### 3. **Hardcoded Query Expansion Ineffective** (HIGH)
- **Issue:** Keyword injection doesn't help Polish queries
- **Example:** Adding English keywords to Polish query doesn't improve vector search
- **Time Cost:** Negligible (0.000s)
- **Quality Cost:** HIGH (poor retrieval for Polish queries)
- **Required:** LLM-based translation instead

#### 4. **No Streaming** (MEDIUM)
- **Issue:** User sees blank screen during generation
- **Current:** `streaming=False`
- **Impact:** Perceived performance worse than actual
- **Fix:** Enable streaming for user mode

#### 5. **Code Search API Broken** (HIGH - IT mode)
- **Issue:** `QdrantClient.search()` method doesn't exist
- **Error:** `'QdrantClient' object has no attribute 'search'`
- **Location:** `app/services/code_hybrid_search.py:117`
- **Impact:** IT mode cannot retrieve code context
- **Cause:** Qdrant client version mismatch

---

## Retrieval Quality Analysis

### User Mode Query Expansion

**Hardcoded Expansion:**
```
Original: "gdzie mogę ustawić limity wagi dla fali?"
Expanded: "gdzie mogę ustawić limity wagi dla fali? max_weight_kg max_weight_b2c_kg..."
```

**Problems:**
1. Polish words still dominate the query
2. English keywords are minority tokens
3. Vector embeddings still prioritize Polish terms
4. No semantic translation

**Better Approach:**
```
Polish Input: "gdzie mogę ustawić limity wagi dla fali?"
LLM Translation: "where to set wave weight limits?"
Combined Query: "where to set wave weight limits? max_weight_kg wave_constraints"
```

---

## Benchmark Environment

**System:**
- Qdrant URL: http://localhost:6333
- Ollama Host: http://localhost:11435
- Python: 3.x
- Platform: Linux

**Models Available:**
- qwen2.5-coder:3b-instruct ✅
- qwen2.5-coder:7b-instruct ✅
- mxbai-embed-large:latest ✅

**Collections:**
- docs: ✅ EXISTS
- code_base: ✅ EXISTS (but search API broken)

---

## Recommendations

### 🔴 Critical (Implement Immediately)

#### 1. Enforce 15s Timeout for User Mode
**File:** `app/services/ai_service.py:347-362`

**Change:**
```python
if mode == "user":
    # Enforce strict 15s timeout for user mode
    if request_timeout is None or request_timeout > 15.0:
        request_timeout = 15.0
    logger.info(f"User mode: enforcing {request_timeout}s timeout")

    self._get_llm(
        mode,
        model_override,
        max_tokens=max_tokens,
        context_window=context_window,
        request_timeout=request_timeout,  # <15s
    )
```

**Impact:** Prevents user waiting >15s

---

#### 2. Reduce LLM Context/Tokens for User Mode
**Problem:** 2048 context window may be too large for 3b model on CPU

**Recommendation:**
- Context Window: 2048 → 1024 (50% reduction)
- Max Tokens: 256 → 200 (22% reduction)
- Similarity Top-K: 3 → 2 (retrieve fewer docs)

**Expected Speedup:** 30-40% faster generation

**File:** `config/ai_assistant_config.json`
```json
{
  "model_settings": {
    "qwen2.5-coder:3b-instruct": {
      "max_tokens": 200,
      "context_window": 1024,
      "similarity_top_k": 2
    }
  }
}
```

---

#### 3. Enable Streaming for User Mode
**File:** `app/services/ai_service.py:133`

**Change:**
```python
return index.as_query_engine(
    similarity_top_k=similarity_top_k or (5 if mode == "user" else 10),
    streaming=(mode == "user")  # Enable for user mode
)
```

**File:** `app/ui/pages/chat_page.py` (already async from 2025-12-27 fix)

**Impact:** User sees partial responses immediately (perceived performance boost)

---

### 🟡 High Priority (Implement Soon)

#### 4. Replace Hardcoded Query Expansion with LLM Translation
**File:** `app/services/ai_service.py:168-177`

**Delete:** `_augment_user_query()` method

**Add:** New method `_translate_query_for_retrieval()`

```python
def _translate_query_for_retrieval(self, query: str, mode: str) -> str:
    """
    Translate Polish user queries to English for better vector retrieval.
    Uses fast 3b model with strict 5s timeout.
    Falls back to original query if translation fails.
    """
    if mode != "user":
        return query

    # Simple heuristic: if query has Polish characters, translate
    if not any(c in query.lower() for c in 'ąćęłńóśźż'):
        return query  # Already English

    try:
        # Use fast model with 5s timeout
        translation_llm = Ollama(
            model=self.llm_model_it_fast,  # qwen2.5-coder:3b-instruct
            base_url=self.ollama_host,
            request_timeout=5.0,  # STRICT TIMEOUT
            temperature=0.0,  # Deterministic
            additional_kwargs={"num_predict": 100}  # Short translation
        )

        prompt = f"""Translate this Polish warehouse question to English.
Keep technical terms: fala=wave, waga=weight, lokalizacja=location.
Output ONLY the English translation.

Polish: {query}
English:"""

        english_query = str(translation_llm.complete(prompt)).strip()
        logger.info(f"Query translated: {query} → {english_query}")
        return english_query

    except Exception as e:
        logger.warning(f"Translation failed, using original query: {e}")
        return query  # FAIL-SAFE
```

**Usage:** Call in `_retrieve_docs_context()` before vector search

**Time Budget:** 5s max (with fallback)

---

#### 5. Fix Code Search API for IT Mode
**File:** `app/services/code_hybrid_search.py:117`

**Issue:** `client.search()` doesn't exist in current Qdrant client version

**Investigation Required:**
- Check Qdrant client version
- Check correct API method name
- Options: `query_points()`, `search_points()`, or `scroll()`

**Workaround:** Disable code search temporarily for IT mode if urgent

---

### 🟢 Medium Priority (Optimize Later)

#### 6. Investigate Ollama Performance
- Check Ollama server logs for slowness
- Test if GPU acceleration available
- Consider switching to faster model variant
- Profile Ollama CPU usage during generation

#### 7. Add Response Caching
- Cache common queries (keyed by hash)
- TTL: 15 minutes
- Storage: In-memory dict or Redis
- Hit rate: Measure and optimize

#### 8. Monitor LLM Performance Metrics
- Log generation time per query
- Track timeout rate
- Alert if >50% queries timeout
- Dashboard for performance monitoring

---

## Expected Performance After Fixes

### User Mode Performance Projection

**Current:**
- Retrieval: 0.2s
- LLM Generation: >30s (timeout)
- **Total: >30s** ❌

**After Critical Fixes:**
- Query Translation: 3-5s (LLM-based)
- Retrieval: 0.2s (unchanged)
- LLM Generation: 8-10s (reduced context + timeout)
- **Total: 11-15s** ✅

**Improvement:** 2× faster, meets 15s target

---

## Testing Plan

### Test Cases

1. **User Mode - Polish Query (Weight)**
   - Query: "gdzie mogę ustawić limity wagi dla fali?"
   - Expected: <15s response
   - Expected: Points to `config/optimization_config.json`

2. **User Mode - Polish Query (Location)**
   - Query: "jak zmienić lokalizację w systemie?"
   - Expected: <15s response
   - Expected: Relevant UI navigation steps

3. **IT Mode - Chunk Size Query**
   - Query: "gdzie ustawione sa wielkości chunk podczas ingestion?"
   - Expected: <60s response
   - Expected: Points to ingestion scripts with line numbers

4. **IT Mode - Code Search**
   - Query: "pokaż kod hybrid search"
   - Expected: <60s response
   - Expected: Code snippets from `code_hybrid_search.py`

---

## Appendix: Raw Benchmark Data

### Full Test Log
```
2025-12-28 20:39:20 - TEST: USER_MODE_WEIGHT_QUERY_3B
Query: gdzie mogę ustawić limity wagi dla fali?
Mode: user
Model: qwen2.5-coder:3b-instruct
Model Settings: max_tokens=256.0, context_window=2048.0, similarity_top_k=3

2025-12-28 20:39:50 - ✅ SUCCESS (with timeout error)
Total Time: 30.465s
Response Length: 21 chars
Response: ❌ AI Error: timed out
```

### Retrieval Detailed Timings
```
User Mode Retrieval:
  Query augmentation: 0.000s
  Vector search: 0.188s
  Prompt building: 0.000s
  Total: 0.188s
  Retrieved: 5 docs, 10007 char prompt

IT Mode Retrieval:
  Vector search: 0.085s
  Code search: FAILED (API error)
  Total: 0.085s
  Retrieved: 8 docs
```

---

## Conclusion

**Performance Issue:** ✅ CONFIRMED
- User mode: 30.5s (2× target)
- Bottleneck: LLM generation (>30s)
- Retrieval: ✅ FAST (0.2s)

**Root Cause:** No timeout enforcement + slow LLM parameters + hardcoded query expansion

**Priority Fixes:**
1. ✅ Enforce 15s timeout (BLOCKER)
2. ✅ Reduce context/tokens (HIGH)
3. ✅ Enable streaming (HIGH)
4. ✅ LLM-based translation (HIGH)
5. ⚠️ Fix code search API (IT mode)

**Expected Result:** 11-15s user mode responses (meets target)

---

**Report Generated:** 2025-12-28 20:45:00
**Next Steps:** Implement critical fixes, then re-benchmark
