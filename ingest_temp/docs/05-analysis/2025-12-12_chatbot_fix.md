# Chatbot Fix - 2025-12-12

## Problem
AI Assistant chatbot was giving generic, unhelpful answers:
- ❌ "Configuration is in Picker Optimization program" (useless)
- ❌ Polish/Ukrainian queries not working properly
- ❌ No specific file paths or parameter names
- ❌ Not using knowledge base effectively

## Root Causes

### 1. Qdrant API Breaking Change
**File**: `app/services/ai_service.py:57`

**Error**:
```python
'QdrantClient' object has no attribute 'search'
```

**Cause**: Qdrant client v1.7.0+ changed API from `search()` to `query_points()`

**Fix**:
```python
# OLD (broken)
results = self.qdrant.search(
    collection_name=self.collection,
    query_vector=query_vector,
    limit=limit
)

# NEW (working)
results = self.qdrant.query_points(
    collection_name=self.collection,
    query=query_vector,
    limit=limit
).points
```

### 2. Multilingual Query Mismatch
**Problem**: Polish/Ukrainian queries didn't match English codebase

**Fix**: Added query enrichment with English technical keywords

```python
def _enrich_query(self, query: str) -> str:
    """Add English keywords to improve search for Polish/Ukrainian queries."""
    # Example: "limitów wagi" → "limitów wagi weight max_weight_kg"
```

**Mappings**:
- "wagi/ваги" → "weight max_weight_kg"
- "fal/хвиль" → "wave configuration constraints"
- "konfiguracja/налаштування" → "config warehouse_setup.yaml"
- "odległość/відстань" → "distance matrix calculation"

### 3. Weak System Prompt
**Problem**: LLM was too generic, didn't point to specific files

**Fix**: Enhanced system prompt with specific instructions

```python
system_prompt = (
    "You are an expert assistant for the Picker Optimization warehouse system. "
    "Answer in the SAME LANGUAGE as the user's question (Polish, Ukrainian, or English). "
    "Use the provided context (code/docs) to give SPECIFIC, ACTIONABLE answers. "
    "\n\nWhen answering configuration questions:"
    "\n- Point to EXACT files: config/warehouse_setup.yaml"
    "\n- Show EXACT parameter names: max_weight_b2c_kg, max_weight_b2b_kg"
    "\n- Explain HOW to change values and WHERE to find them in the UI"
    # ...
)
```

### 4. Ollama Container Not Restarting
**File**: `docker-compose.yml:50`

**Problem**: Ollama container missing `restart` policy, exited and didn't come back up

**Fix**:
```yaml
ollama:
  image: ollama/ollama:latest
  container_name: picker_ollama
  restart: unless-stopped  # ADDED
  ports:
    - "11435:11434"
```

## Results

### Before
```
Q: Gdzie mogę znaleźć konfigurację limitów wagi dla fal?
A: Konfiguracja znajduje się w programie Picker Optimization.
   ❌ Generic, useless
```

### After
```
Q: Gdzie mogę znaleźć konfigurację limitów wagi dla fal?
A: Konfiguracja limitów wagi znajduje się w pliku
   `config/warehouse_setup.yaml`.

   Parametry:
   - max_weight_b2c_kg: Limit dla B2C
   - max_weight_b2b_kg: Limit dla B2B

   ✅ Specific, actionable, correct!
```

## Test Results

### Polish Query
```
Query: Gdzie mogę znaleźć konfigurację limitów wagi dla fal?
Response: ✅ Points to warehouse_setup.yaml
          ✅ Shows exact parameter names
          ✅ Explains how to change values
```

### Ukrainian Query
```
Query: Як додати нову метрику відстані?
Response: ✅ Answers in Ukrainian
          ✅ Provides code examples
          ✅ References specific files
```

### English Query
```
Query: How does the distance matrix work?
Response: ✅ Technical explanation
          ✅ References matrix_builder.py
          ✅ Explains construction and usage
```

## Files Modified
1. `app/services/ai_service.py` - Fixed Qdrant API, added query enrichment, improved prompt
2. `docker-compose.yml` - Added restart policy to Ollama
3. `scripts/test_chatbot.py` - Created diagnostic test script

## Verification
```bash
# Test chatbot
python scripts/test_chatbot.py

# Check containers
docker-compose ps

# Access UI
http://localhost:8501
```

## Knowledge Base Stats
- **Collection**: picker_knowledge
- **Total chunks**: 7,527
- **Embedding model**: nomic-embed-text (768 dimensions)
- **LLM models**: qwen2.5-coder:3b (fast), qwen2.5-coder:7b (smart)

## Next Steps (Optional Improvements)
1. Add more keyword mappings for common queries
2. Fine-tune chunk sizes for better context
3. Add caching for frequently asked questions
4. Consider multilingual embedding model (mxbai-embed-large)
5. Add user feedback mechanism to improve responses
