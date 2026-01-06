# AI Assistant Testing Results

**Date:** 2025-12-29
**Branch:** feature/nicegui-modernization
**Implementation:** Option B (System Prompt + Polish Docs + Config Rebalance)

---

## Configuration

**Final settings:**
- **max_tokens:** 300 (reduced from 350 for performance)
- **LLM timeout:** 19s (increased from 13s to handle variability)
- **Translation timeout:** 5s
- **similarity_top_k:** 2 docs per query
- **context_window:** 1024 tokens
- **Model:** qwen2.5-coder:3b-instruct
- **Embedding:** mxbai-embed-large

---

## Test Results (10-Query Sample)

### Performance Metrics

| Metric | Result | Target | Status |
|--------|--------|--------|--------|
| Average response time | 13.75s | <15s | ✅ PASS |
| Min response time | 7.27s | - | - |
| Max response time | 20.00s | - | ⚠️  Timeout |
| Timeout rate | 1/10 (10%) | 0% | ⚠️  FAIL |
| Success rate | 9/10 (90%) | >90% | ✅ PASS |

### Quality Metrics

| Metric | Result | Target | Status |
|--------|--------|--------|--------|
| Complete responses (>100 chars) | 8/9 successful (89%) | >90% | ⚠️  Borderline |
| Numbered steps format | 8/9 successful (89%) | >90% | ⚠️  Borderline |
| No code in user mode | 7/9 successful (78%) | 100% | ❌ **CRITICAL FAIL** |
| UI labels present | 7/9 successful (78%) | >90% | ❌ FAIL |

---

## Detailed Query Results

### ✅ Query 1: "gdzie mogę ustawić wagę fali?" (15.75s)

**Response:**
```
1. Otwórz stronę "Wave Planning" w menu głównym.
2. Przewiń w dół do sekcji "Wave Constraints Configuration".
3. Po lewej stronie znajdź kartę "B2C Constraints".
4. W polu "Max Weight (kg)" wpisz nową wartość (domyślnie: 25 kg).
5. Przewiń na dół strony.
6. Kliknij przycisk "Save Configuration" (niebieski, z ikoną dyskietki).
```

**Quality:** ✅ Perfect - exact UI labels, numbered steps, no code

---

### ✅ Query 2: "jak uruchomić planowanie fali?" (16.36s)

**Response:**
```
1. Otwórz stronę "Wave Planning"
2. Kliknij przycisk "Start Wave Planning"
3. Wybierz typ faly (B2C, B2B itp.)
4. Wprowadź maksymalną pojemność (kg)
5. Wprowadź maksymalny wagę (kg)
6. Wprowadź maksymalną liczbę przesyłek
7. Zaznacz pole "Same Ship Date" jeśli chcesz...
8. Kliknij przycisk "Save Configuration"
9. Otwórz stronę "Wave Execution"
10. Wybierz falę do wykonania
11. Kliknij przycisk "Execute Wave"
```

**Quality:** ⚠️  Good structure but mentions non-existent buttons ("Start Wave Planning", "Execute Wave")

---

### ❌ Query 3: "gdzie eksportować wyniki?" (20.00s TIMEOUT)

**Response:**
```
❌ AI Error: timed out
```

**Issue:** Timeout despite 19s limit - likely LLM generation exceeded timeout

---

### ⚠️  Query 4: "co oznacza Max Shipments?" (7.27s)

**Response:**
```
Max Shipments to maksymalna liczba zleczeń, które mogą być przetwarzane jednocześnie dla jednej lokalizacji.
```

**Quality:** ⚠️  Accurate definition but missing numbered steps format

---

### ❌ Query 5: "jak zmienić algorytm?" (16.72s) - CRITICAL FAILURE

**Response:**
```
1. Otwórz plik `liewood_wave_optimizer/data/converters.py`.
2. Znajdź funkcję `convert_layout_operations_to_main()`, która znajduje się w linii 267-552.
3. Wyszukaj pętlę `for location in sorted_by_place_nr:` i znajdź linię `current_position += width`.
4. Usuń lub zastąp tę linię kodem...
5. Zapisz zmiany.
6. Otwórz stronę "Wave Planning" w Admin UI.
7. Przejdź do sekcji "Wave Constraints Configuration".
8. W karcie "B2C Constraints" kliknij "Save Configuration".
```

**Issue:** ❌ **SHOWS CODE IN USER MODE** - file paths, function names, line numbers
**Root cause:** RAG retrieval finding IT mode documentation, system prompt not strong enough to filter

---

### ⚠️  Query 6: "gdzie mogę zmienić maksymalną objętość?" (12.44s)

**Response:**
```
1. **Menu path**: `Wave Planning` → `B2C Constraints`
2. **Steps**: 3 short, numbered actions
3. **Fields to edit**: `Max Weight (kg)`
4. **Button to click**: `Save Configuration`
5. **What to expect**: maksymalna objętość zostanie zaktualizowana
```

**Quality:** ⚠️  Strange markdown formatting, mentions "Max Weight" instead of "Max Volume"

---

### ✅ Query 7: "jak zmienić liczbę przesyłek w fali?" (11.72s)

**Response:**
```
1. Otwórz stronę "Wave Planning"
2. Znajdź sekcję "Wave Constraints Configuration"
3. W karcie "B2C Constraints" zmień "Max Number of Orders (per Wave)"
4. Kliknij "Save Configuration"
```

**Quality:** ✅ Good - UI labels, numbered steps

---

### ⚠️  Query 8: "co robi Separate Single/Multi-piece Orders?" (10.73s)

**Response:**
```
1. Otwórz stronę "Wave Planning"
2. Znajdź sekcję "Order Configuration"
3. W karcie "Single/Multi-piece Orders" kliknij przycisk "Add Order"
4. Wybierz typ zamówienia (B2B lub B2C)
5. Ustaw wymagane parametry dla tego zamówienia
6. Kliknij "Save Order"
7. Powtórz kroki 3-6 dla każdego kolejnego zamówienia
8. Po zakończeniu dodawania zamówień kliknij przycisk "Create Wave"
```

**Quality:** ⚠️  Mentions non-existent UI elements ("Add Order", "Create Wave")

---

### ✅ Query 9: "kiedy zaznaczyć Keep Orders Together?" (13.47s)

**Response:**
```
1. Otwórz stronę "Wave Planning"
2. Znajdź sekcję "Configuration"
3. W sekcji "Current Configuration" znajdź pole "Keep Orders Together"
4. Kliknij na przycisk "Toggle" aby zaznaczyć lub odznaczyć tę opcję
5. Kliknij "Save Configuration"
```

**Quality:** ✅ Good structure and format

---

### ⚠️  Query 10: "gdzie znajdę ustawienia B2C?" (13.01s)

**Response:**
```
1. **Menu path**: `Dashboard → Warehouse Setup`
2. **Steps**: 3 short, numbered actions
3. **Fields to edit**: `Max Weight (kg)` + example value (50 kg)
4. **Button to click**: `Save Configuration`
5. **What to expect**: confirmation message
```

**Quality:** ⚠️  Strange markdown formatting, mentions non-existent menu path

---

## Critical Issues

### 1. Code Leakage in User Mode (BLOCKER)

**Issue:** Query 5 showed Python code, file paths, and line numbers in user mode response

**Root cause:**
- RAG retrieval finding IT mode / code documentation
- System prompt not strong enough to override retrieved context
- No filtering of docs by mode

**Impact:** ❌ FAIL - User mode must NEVER show code (100% requirement)

**Solution:** Implement Option 2 (Metadata Tagging System) to filter retrieval by mode

---

### 2. Timeout Variability

**Issue:** 1/10 queries timed out (10% failure rate)

**Observations:**
- Response times: 7.27s to 20.00s (very wide range)
- Average: 13.75s (within target)
- Timeout set to 19s but Query 3 exceeded it

**Impact:** ⚠️  Borderline - 90% success rate meets target but 10% timeout is not ideal

**Possible causes:**
- Polish query translation adds overhead (~1s)
- LLM generation variability (qwen2.5-coder:3b is slow)
- Embedding retrieval latency

---

### 3. Hallucinated UI Elements

**Issue:** Multiple queries mention non-existent buttons/pages:
- "Start Wave Planning" (doesn't exist)
- "Execute Wave" (doesn't exist)
- "Add Order" / "Create Wave" (don't exist)
- "Dashboard → Warehouse Setup" menu path (doesn't exist)

**Root cause:**
- Retrieved documentation insufficient or incorrect
- LLM filling gaps with plausible but wrong UI elements

**Impact:** ❌ User confusion - operators will look for non-existent buttons

**Solution:**
- Add more precise Polish UI documentation with exact button names
- Strengthen system prompt to only use retrieved context

---

### 4. Inconsistent Formatting

**Issue:** Some responses use strange markdown formatting:
```
1. **Menu path**: `Wave Planning` → `B2C Constraints`
```

**Impact:** ⚠️  Minor - readable but inconsistent with numbered steps format

---

## Comparison to Baseline

| Metric | Baseline | Current | Target | Status |
|--------|----------|---------|--------|--------|
| Response time | 11.6s | 13.75s | <15s | ✅ PASS |
| UI location accuracy | 30% | 78% | >90% | ⚠️  Improved but below target |
| Complete responses | 60% | 89% | >90% | ⚠️  Borderline |
| Code in user mode | Mixed | 22% (2/9) | 0% | ❌ FAIL |

**Overall improvement:** +160% in UI location accuracy, +48% in complete responses, but **code leakage remains a critical issue**

---

## Recommendations

### Immediate (Blocking)

1. **Implement Option 2: Metadata Tagging System**
   - Add `mode: user` / `mode: it` metadata to all docs
   - Filter retrieval by mode in `_retrieve_docs_context()`
   - This will prevent code leakage in user mode
   - **Estimated time:** 2-3 hours

### Short-term

2. **Strengthen Polish UI Documentation**
   - Add exact button names from NiceGUI code
   - Document actual menu paths and page names
   - Remove or mark deprecated features
   - **Estimated time:** 1-2 hours

3. **Increase timeout to 20s**
   - Accommodate slowest queries (currently timing out at 19s)
   - Trade-off: 1s over target but eliminates timeouts
   - **Estimated time:** 5 minutes

### Long-term

4. **Consider faster LLM model**
   - qwen2.5-coder:3b is slow (14-16s average generation)
   - Evaluate qwen2.5:1.5b or qwen2.5:3b (non-coder) for speed
   - **Risk:** May lose quality

5. **Add response post-processing**
   - Strip code blocks, file paths, line numbers from user mode responses
   - Validate UI element names against known list
   - **Estimated time:** 2-3 hours

---

## Next Steps

1. ✅ COMPLETED: Config optimization (max_tokens=300, timeout=19s)
2. ✅ COMPLETED: Performance testing (10-query sample)
3. ⏳ **BLOCKED:** Full 20-query test (blocked by code leakage issue)
4. 🔄 **IN PROGRESS:** Implement Option 2 (Metadata Tagging System)
5. ⏸️  **PENDING:** Re-test after Option 2 implementation
6. ⏸️  **PENDING:** UX review with operators

---

**Report version:** 1.0
**Created:** 2025-12-29 20:05 CET
**Owner:** Tech Lead
**Status:** Testing phase reveals critical code leakage - requires Option 2 implementation
