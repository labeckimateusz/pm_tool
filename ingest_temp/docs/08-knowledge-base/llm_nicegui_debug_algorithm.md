# LLM NiceGUI Debug & Fix Algorithm

Purpose: provide a deterministic procedure for LLM agents (Codex, Claude, Gemini) to diagnose and fix NiceGUI UI issues without band-aids.

---

## A. Fast Classification (30–60s)
1. Read the full stack trace.
2. Identify the failure class:
   - `Invalid value` (ChoiceElement validation)
   - Event payload decode (`int object is not subscriptable`)
   - Snapshot/lifecycle (data exists but UI empty)
   - Provider/data normalization (empty lists)
3. Locate the boundary:
   - NiceGUI element (`select.py`, `choice_element.py`)
   - Panel handler (`on_change`)
   - Provider/factory

---

## B. Mandatory Instrumentation (DEBUG only)
Add logs in exactly these places:
1. Before `ui.select(...)`:
   - type(options), len/options sample
   - value, type(value)
2. In `on_change` handler:
   - received value, type(value)
3. In provider factory:
   - counts: sources, classes, waves (per source)

Never add `try/except Exception` around widgets.

---

## C. Critical NiceGUI Semantics (DO NOT GUESS)
If `ui.select` options are a `dict`:
- **dict KEYS are treated as allowed values**
- **dict VALUES are treated as labels**

Implication:
- If `value="plan"` must be valid, then options MUST contain key `"plan"`.
- `{label: value}` is invalid for NiceGUI ChoiceElement.

---

## D. Canonical Options Standard (Project-Wide)
Use exactly one convention everywhere:

```
options = {value: label}
```

Examples:
- Source: `{ "plan": "Planning – V1", "bench:0": "Benchmark – V2" }`
- Class: `{ "B2B_MULTI": "B2B_MULTI" }`
- Wave: `{ wave_key: wave_label }`

All values MUST be `str`.

---

## E. Validation Rule (Deterministic)
For dict options:
- Allowed values = `set(options.keys())`
- If `value not in allowed` → set to `None`

Never auto-fallback to first option.

---

## F. Dependent Filters (Reset Chain)
For Source → Class → Wave:
- Source change: reset Class and Wave
- Class change: reset Wave
- Handlers update state ONLY and call `refresh()`

Never construct UI elements inside `on_change`.

---

## G. Lifecycle & Snapshot Control
If data is produced after user actions (Generate/Benchmark):
- Use `provider_factory()` or explicit `refresh()`
- Provider must read current state (session-scoped if needed)

---

## H. Regression Tests (Minimum Bar)
Add at least one logic-level test for:
- dict option validation (keys semantics)
- provider output → options conversion
- snapshot/factory rebuild behavior

`py_compile` alone is insufficient.

---

## I. Forbidden Patterns
- `{label: value}` options
- Quasar props (`emit-value`, `map-options`, `option-*`) unless unavoidable
- UI construction inside event handlers
- Broad exception swallowing

---

## J. Definition of Done (UI)
1. Options follow `{value: label}` everywhere
2. Values are strings
3. Reset chain works
4. No snapshot state
5. Tests added
6. Smoke steps listed

