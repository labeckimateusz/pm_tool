# UI Architecture (NiceGUI + FastAPI)

This document describes the **intended, stable UI architecture** for this project. Its purpose is to give humans and LLM agents a clear mental model of how UI pieces fit together, where state lives, and where logic belongs.

---

## 1. High-Level Flow

```
User Action
   ↓
NiceGUI Page
   ↓
NiceGUI Panel / Component
   ↓
Provider / Adapter
   ↓
Service / Algorithm / Data Source
```

Each layer has a **strict responsibility boundary**.

---

## 2. NiceGUI Page

### Responsibility
- Page composition (tabs, layout)
- Owning *session-level UI state*
- Triggering long-running actions (Generate, Benchmark)

### Must NOT
- Perform domain filtering
- Normalize raw data
- Build complex UI logic inline

### Example State Owned by Page
- `self.waves`
- `self.benchmark_details`
- `self.plan_label`

---

## 3. NiceGUI Panel / Component

### Responsibility
- Rendering UI controls (selects, buttons, plots)
- Holding **minimal local state** (selected IDs, errors)
- Validating UI inputs

### Key Rules
- Panels must be **stateless with respect to data**
- Dynamic data is accessed via `provider_factory()`
- Panels must support `refresh()`

### Must NOT
- Cache provider outputs
- Depend on object identity of the Page

---

## 4. Provider / Adapter Layer

### Responsibility
- Normalize raw domain data
- Expose **stable IDs** and predictable structures
- Translate domain models → UI-friendly shapes

### Example Responsibilities
- Build source/class/wave indices
- Generate stable `wave_key`
- Filter empty classes if required

### Must NOT
- Access UI state directly
- Render labels based on UI context

---

## 5. Service / Algorithm Layer

### Responsibility
- Execute planning / benchmark algorithms
- Perform heavy computation
- Return raw results

### Must NOT
- Know about UI
- Format UI labels

---

## 6. State & Lifecycle Model

### 6.1 Session Scope
- Page objects may be re-instantiated
- Do not rely on page object identity

### 6.2 Durable UI State
- Long-lived results must live in session-scoped storage
- Providers read from that state via the Page

---

## 7. Select & Event Contract (Summary)

- Select options use `{value: label}`
- `value` is always `str`
- Handlers update state only + call `refresh()`
- UI construction happens in render functions only

---

## 8. Failure Modes This Architecture Prevents

- Snapshot state bugs
- Invalid value errors in selects
- UI logic creeping into providers
- Accidental modification of stable features

---

## 9. Governance

Any UI change must comply with:
- UI_CONTRACTS.md
- NICEGUI_RULES_SELECTS.md
- NICEGUI_DOD.md

Non-compliant changes must not be merged.

