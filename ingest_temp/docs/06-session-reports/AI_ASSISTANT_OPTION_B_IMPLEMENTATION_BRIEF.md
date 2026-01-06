# AI Assistant Option B Implementation Brief

**Date:** 2025-12-29
**Decision:** APPROVED by Tech Lead
**Branch:** feature/nicegui-modernization
**Priority:** CRITICAL (Score: 21)

---

## Executive Summary

**Problem:** AI Assistant gives wrong/incomplete answers to Polish UI queries (30% accuracy)
**Solution:** Option B (Balanced Fix) - System prompt + user guides + config rebalance
**Expected Result:** 90% accuracy, <15s response time
**Risk:** LOW (all additive, easy rollback)
**Effort:** 7 hours (~1 day)

---

## Option B: Balanced Fix (APPROVED)

### Components

1. **System Prompt Differentiation** (2h)
2. **Polish User Guide Documentation** (3h)
3. **Config Rebalance** (2h)

### Success Metrics

- UI location accuracy: 30% → 90%
- Complete responses: 60% → 90%
- Response time: 11.6s → ~14s (<15s ✅)

---

## Phase 1: System Prompt (2 hours)

### Files to Modify
- `app/services/ai_service.py` (lines ~210-250)

### Implementation

**Add method:**
```python
def _get_system_prompt(self, mode: str) -> str:
    """Get mode-specific system prompt for RAG responses."""
    if mode == "user":
        return """Jesteś asystentem aplikacji magazynowej dla operatorów.

ZASADY:
- Odpowiadaj TYLKO instrukcjami UI krok po kroku
- NIE pokazuj kodu źródłowego
- NIE używaj terminów technicznych (np. "konfiguracja YAML")
- Podaj DOKŁADNE nazwy przycisków/stron/pól z UI
- Format: numerowana lista kroków

PRZYKŁAD DOBREJ ODPOWIEDZI:
1. Otwórz stronę "Wave Planning"
2. Znajdź sekcję "Wave Constraints Configuration"
3. W karcie "B2C Constraints" zmień "Max Weight (kg)"
4. Kliknij "Save Configuration"

PRZYKŁAD ZŁEJ ODPOWIEDZI:
"Przejdź do panelu zarządzania... edytuj plik config..."
"""
    else:  # IT mode
        return """You are a technical documentation assistant for developers.

RULES:
- Provide detailed technical explanations
- Include code examples when relevant
- Reference file paths and line numbers
- Use technical terminology

EXAMPLE:
The max weight is configured in app/ui/pages/wave_page.py:1265
via ui.number() component bound to config_form['b2c']['max_weight_kg'].
"""
```

**Update LLM calls** (in `ask()` method):
```python
# Current (line ~240):
response = llm.complete(prompt)

# Change to:
system_prompt = self._get_system_prompt(mode)
messages = [
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": prompt}
]
response = llm.chat(messages)
```

### Testing
- Test 10 Polish queries (5 user mode, 5 IT mode)
- Verify no code in user mode responses
- Verify code examples in IT mode responses

---

## Phase 2: Polish User Guide Documentation (3 hours)

### Files to Create

**1. Wave Planning UI Guide**
- Path: `docs/04-user-guides/wave_planning_ui_guide.md`
- Content: Polish step-by-step instructions for wave planning tasks

**Example Content:**
```markdown
# Przewodnik: Planowanie Fal (Wave Planning)

## Jak Ustawić Maksymalną Wagę Fali

### Dla Fal B2C
1. Otwórz stronę **Wave Planning** (menu główne lub http://localhost:8080/wave)
2. Przewiń do sekcji **"Wave Constraints Configuration"**
3. W lewej karcie **"B2C Constraints"** znajdź pole **"Max Weight (kg)"**
4. Wpisz nową wartość (domyślnie: 25 kg)
5. Kliknij przycisk **"Save Configuration"** na dole strony
6. Pojawi się potwierdzenie "Configuration saved successfully"

### Dla Fal B2B
(analogiczne kroki, prawa karta "B2B Constraints")

## Jak Uruchomić Planowanie Fali

1. Na stronie **Wave Planning**
2. Sekcja **"Run Wave Planning"**
3. Wybierz algorytm z listy rozwijanej
4. (Opcjonalnie) Zaznacz "Enable ILS Post-Optimization"
5. Kliknij **"Run Wave Planning"**
6. Poczekaj na wyniki (5-15 sekund)

## Co Zrobić Po Planowaniu

1. Wyniki pojawią się w tabeli poniżej
2. Możesz eksportować do Excel: kliknij **"Export Waves"**
3. Możesz zapisać do Oracle: kliknij **"Save to Oracle"** (wymaga połączenia)
4. Możesz zobaczyć mapę trasy: kliknij numer fali w tabeli
```

**2. AI Assistant UI Guide**
```markdown
# Przewodnik: AI Assistant

## Gdzie Znaleźć Asystenta

1. Otwórz aplikację: http://localhost:8080
2. W menu bocznym kliknij **"Chat"** lub **"AI Assistant"**

## Jak Zadać Pytanie

1. W polu tekstowym wpisz pytanie po polsku
2. Kliknij **"Send"** lub naciśnij Enter
3. Poczekaj na odpowiedź (5-15 sekund)

## Przykładowe Pytania

- "Gdzie mogę ustawić wagę fali?"
- "Jak uruchomić planowanie fali?"
- "Gdzie eksportować wyniki?"
```

### Re-indexing
```bash
# After creating docs
python scripts/data/ingest_knowledge.py

# Verify collection
# Expected: ~50-100 new chunks in "docs" collection
```

### ⚠️ **RISK: Polish UI Terminology Consistency** (Added per feedback)

**Issue:** Golden responses must use **exact UI labels**, not synonyms.

**Mitigation:**
- User guides MUST quote exact button/field names from NiceGUI code
- Test suite validates label accuracy (not just semantic correctness)
- UI label changes MUST trigger doc updates

**Example:**
- ✅ Correct: "Max Weight (kg)" (exact field label from wave_page.py:1265)
- ❌ Wrong: "Maksymalna waga" (Polish translation, not UI text)

---

## Phase 3: Config Rebalance (2 hours)

### Files to Modify
- `config/ai_assistant_config.json`

### Changes

**Current (User Mode):**
```json
{
  "user_mode": {
    "primary_model": "qwen2.5-coder:3b",
    "max_tokens": 100,
    "context_window": 512,
    "similarity_top_k": 1
  }
}
```

**New (User Mode):**
```json
{
  "user_mode": {
    "primary_model": "qwen2.5-coder:3b",
    "max_tokens": 200,        // +100% (complete answers)
    "context_window": 1024,   // +100% (fit UI docs)
    "similarity_top_k": 2,    // +100% (more context)
    "translation_timeout": 5.0  // +66% (more reliable)
  }
}
```

**IT Mode (unchanged):**
```json
{
  "it_mode": {
    "primary_model": "qwen2.5-coder:3b",
    "max_tokens": 384,
    "context_window": 2048,
    "similarity_top_k": 3
  }
}
```

### Performance Impact Estimate
- Current: 11.6s avg
- Expected: ~14s avg (+20%)
- Target: <15s ✅

### Rollback (instant)
```bash
git checkout config/ai_assistant_config.json
```

---

## Safety Net

### Tests to Create

**File:** `tests/test_ai_assistant_polish_ui.py`

**Content:**
```python
import pytest
from app.services.ai_service import AIService

# Golden queries and expected responses
GOLDEN_QUERIES = [
    {
        "query": "gdzie mogę ustawić wagę fali?",
        "expected_keywords": ["Wave Planning", "Wave Constraints Configuration", "Max Weight (kg)", "Save Configuration"],
        "forbidden_keywords": ["yaml", "config/", "code", "python"]
    },
    {
        "query": "jak uruchomić planowanie fali?",
        "expected_keywords": ["Wave Planning", "Run Wave Planning", "wybierz algorytm"],
        "forbidden_keywords": ["yaml", "config/", "code"]
    },
    # ... 18 more queries
]

@pytest.mark.parametrize("test_case", GOLDEN_QUERIES)
def test_polish_ui_query_quality(test_case):
    """Test AI Assistant response quality for Polish UI queries."""
    service = AIService()
    response = service.ask(test_case["query"], mode="user")

    # Check expected keywords present
    for keyword in test_case["expected_keywords"]:
        assert keyword in response, f"Missing keyword: {keyword}"

    # Check forbidden keywords absent
    for keyword in test_case["forbidden_keywords"]:
        assert keyword not in response, f"Forbidden keyword found: {keyword}"

    # Check response format (numbered steps)
    assert any(line.strip().startswith(("1.", "1)")) for line in response.split("\n")), \
        "Response should be numbered steps"
```

**Performance Test:**
```python
def test_user_mode_performance():
    """Verify user mode stays under 15s target."""
    import time
    service = AIService()

    start = time.time()
    response = service.ask("gdzie mogę ustawić wagę fali?", mode="user")
    duration = time.time() - start

    assert duration < 15.0, f"Response took {duration:.1f}s (target: <15s)"
    assert len(response) > 50, "Response too short (incomplete)"
```

### Golden Dataset
**File:** `tests/golden/ai_responses_polish_ui.json`

```json
[
  {
    "query": "gdzie mogę ustawić wagę fali?",
    "expected_response": "1. Otwórz stronę \"Wave Planning\"\n2. Przewiń do sekcji \"Wave Constraints Configuration\"\n3. W karcie \"B2C Constraints\" lub \"B2B Constraints\" zmień pole \"Max Weight (kg)\"\n4. Kliknij \"Save Configuration\""
  }
]
```

---

## Rollback Plan

### Quick Rollback (5 minutes)

**Step 1: Revert Code**
```bash
git log --oneline -10  # Find commit SHA
git revert <commit-sha>
```

**Step 2: Revert Config**
```bash
git checkout HEAD~1 config/ai_assistant_config.json
```

**Step 3: Re-index (remove new docs)**
```bash
# Delete user guides
rm -rf docs/04-user-guides/

# Re-index without user guides
python scripts/data/ingest_knowledge.py
```

**Step 4: Restart Service**
```bash
docker-compose restart admin
```

**Total Time:** <5 minutes

---

## Hand-offs

### @test-agent
**Task:** Create `tests/test_ai_assistant_polish_ui.py` with 20 golden query/response pairs
**Priority:** HIGH
**Deadline:** Before implementation
**Acceptance:** All 20 tests pass with Option B changes

### @ux-review (Post-Implementation)
**Task:** Validate operator experience with new response format

**Brief:**
```
Context:
- Operator-facing assistant
- Polish UI guidance only (no code)
- Target: clarity, step order, label accuracy
- Mode: NiceGUI / event-driven

Review focus:
- Are responses actionable step-by-step?
- Are UI labels exact?
- Is verbosity appropriate for operators?
```

---

## Implementation Sequence

**Day 1: Morning (4h)**
1. Phase 1: System Prompt (2h)
2. Phase 2: User Guides (start, 2h)

**Day 1: Afternoon (3h)**
3. Phase 2: User Guides (finish, 1h)
4. Re-index documentation (0.5h)
5. Phase 3: Config Rebalance (0.5h)
6. Testing (1h)

**Total: 7 hours**

---

## Success Criteria

### Performance
- ✅ User mode response time: <15s avg (currently 11.6s → target ~14s)
- ✅ Translation success rate: >80% (currently ~50%)
- ✅ Query timeout rate: <5% (currently ~15%)

### Quality
- ✅ UI location accuracy: >90% (currently 30%)
- ✅ Complete responses: >90% (currently 60%)
- ✅ Correct file/line citations: >80% (currently 0%)
- ✅ No code in user mode: 100%

### Operator Satisfaction
- ✅ Answers point to correct UI page/section
- ✅ Responses include actionable steps
- ✅ Labels match actual UI text (not synonyms)

---

## Status Tracking

- [ ] Phase 1: System Prompt implemented
- [ ] Phase 2: User Guides created
- [ ] Re-index completed
- [ ] Phase 3: Config updated
- [ ] Tests passing (20/20)
- [ ] Performance validated (<15s)
- [ ] @ux-review completed
- [ ] Production deployment approved

---

**Version:** 1.0
**Created:** 2025-12-29
**Owner:** Tech Lead
**Status:** READY FOR IMPLEMENTATION
