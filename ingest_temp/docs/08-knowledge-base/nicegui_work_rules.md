# NiceGUI Work Rules (Project Standard)

Updated: 2025-12-25 — added mandatory NiceGUI UI contract.

## Scope
These rules apply to all UI work in NiceGUI in this repository. They exist to prevent regressions, runtime event mismatches, and state/lifecycle bugs.

---

## Project UI Contract (NiceGUI) — mandatory in every project

---
Rule 1 — Single UI State Model
Each screen/panel must have exactly one state model (dataclass or Pydantic).
Event handlers must not rebuild UI structure. Handlers may only:
- validate input,
- update the state model,
- trigger a single refresh() (or equivalent) to re-render based on state.

Rule 2 — Provider Boundary (value→label only)
All select/choice components must receive options strictly as dict[value, label].
Never pass {label: value} to NiceGUI choice elements.
A provider layer must be responsible for:
- building options,
- selecting defaults,
- enforcing reset chains (upstream change resets downstream),
- returning only UI-ready option dictionaries and safe default values.

Rule 3 — Select Contract Tests (regression-proof)
Every NiceGUI project must include a regression test for selection contracts:
- options keys include all legal values,
- any assigned value is either one of the keys or None,
- invalid value assignment results in None plus a clear log message,
- reset chain works (e.g., Source→Class→Wave: changing Source resets Class and Wave; changing Class resets Wave).

Rule 4 — Dirty-state prevention (reset chain is mandatory)
Upstream changes must never leave downstream selects in an invalid state:
- changing Source resets Class and Wave,
- changing Class resets Wave,
- providers must validate before setting values,
- UI must treat invalid/unknown selections as None and prompt the user to re-select.
---

## 1) Data/Options Contracts

### 1.1 Select options format
- **Default**: `ui.select` options MUST be a Python dict: `{label: value}`.
- **Avoid** list-of-dicts and Quasar mapping unless there is a strong reason.

### 1.2 Value types
- All select values MUST be `str`.
- Convert IDs eagerly: `str(wave_id)`, `str(index)`, etc.

### 1.3 Deterministic validation
- Before rendering a select, validate the current selection:
  - if `value not in allowed_values` → set `value = None`.
- Never keep stale selections.

---

## 2) Dependent Filters

### 2.1 Reset chain
For dependent filters (e.g., Source → Class → Wave):
- Source change resets Class and Wave.
- Class change resets Wave.

### 2.2 No partial render
- Rendering must only occur after valid selections are complete.
- Prefill must follow a strict order: set source → rebuild classes → set class → rebuild waves → set wave → render.

---

## 3) Lifecycle & Refresh

### 3.1 No snapshot state
If UI options depend on results produced after user actions (Generate/Benchmark):
- Never store a frozen provider/derived options at page render time.

### 3.2 provider_factory pattern (preferred)
- Pass `provider_factory: Callable[[], Provider]` into panels.
- Panels call the factory when building options and on refresh.

### 3.3 Explicit refresh
- Panels must provide a `Refresh` action when data can change over time.
- After Generate/Benchmark, you may additionally call panel.refresh() if a panel instance exists.

---

## 4) Separation of Concerns

### 4.1 UI responsibilities
- Presentation
- Minimal state (selected IDs, loading/error)
- Input validation and user messaging

### 4.2 Provider/service responsibilities
- Data normalization (adapters)
- Filtering/grouping/indexing
- Stable IDs

UI must not implement domain filtering beyond wiring.

---

## 5) Error Handling & Observability

### 5.1 No broad try/except around widgets
- Never wrap `ui.select(...)` (or other widgets) in `try/except Exception`.
- Use explicit guards:
  - `if not options: show "No data yet"`

### 5.2 Logging rules
- Use `logger`, not `print()`.
- Do not swallow exceptions (`except: pass`).
- Debug logs should include:
  - option counts
  - sample values (first 1–3)
  - selected value and type

Keep logs at DEBUG unless operationally needed.

---

## 6) Testing Requirements (Minimum Bar)

Each NiceGUI change must include at least one logic-level test:
- validation tests (e.g., `_validated_value`)
- option conversion tests (provider output → dict options)
- lifecycle/snapshot tests (factory rebuild behavior)

`py_compile` is not a substitute for tests.

---

## 7) FEATURE_REGISTRY Gate

Before changing UI behavior:
- Read `FEATURE_REGISTRY_DONE.md` and `FEATURE_REGISTRY_INPROGRESS.md`.
- If a touched feature is STABLE/DONE/FROZEN/PROTECTED:
  - do not change behavior;
  - integrate via adapters/providers;
  - add tests/logging only.

Every PR must state the registry entries read and whether any stable features were touched.

---

## 8) Definition of Done (UI)

A NiceGUI task is done only if:
1) Select options use dict format and values are strings.
2) Downstream resets are deterministic.
3) No snapshot state; refresh/factory works.
4) No broad exception masking.
5) Tests added/updated.
6) Manual smoke steps are listed (3–5 clicks) and pass.
