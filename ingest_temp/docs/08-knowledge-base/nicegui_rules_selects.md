# NiceGUI Select Rules (Non‑Negotiable)

These rules define how `ui.select` MUST be used in this repository.

---

## 1) Options Format
Always use:
```
{value: label}
```

Never:
- `{label: value}`
- list-of-dicts for select options

Reason: NiceGUI ChoiceElement treats dict KEYS as values.

---

## 2) Value Types
- All select values MUST be `str`.
- Convert IDs eagerly: `str(wave_id)`, `str(index)`.

---

## 3) Validation
- For dict options: validate against `options.keys()`.
- Invalid value → `None`.
- No silent fallback to first option.

---

## 4) Event Handling
- `on_change` handlers update state only.
- Do NOT construct UI elements inside handlers.
- Trigger UI updates via `refresh()`.

---

## 5) Dependent Dropdowns
For chains like Source → Class → Wave:
- Source change resets Class + Wave
- Class change resets Wave

---

## 6) Lifecycle & Refresh
- If options depend on runtime results, use `provider_factory()`.
- Avoid snapshot state in panels.
- Optional: explicit Refresh button.

---

## 7) Provider Boundary
- Providers normalize data and IDs.
- UI consumes already-normalized structures.
- UI must not implement domain filtering.

---

## 8) Logging
- Use DEBUG logs only.
- Log counts and small samples.
- No `print()`.

---

## 9) Forbidden Practices
- Quasar select props (`emit-value`, `map-options`, `option-*`) by default
- Broad `try/except` around widgets
- Mixed option formats across selects

---

## 10) PR Gate
Any PR touching NiceGUI must confirm:
- options follow `{value: label}`
- tests updated
- FEATURE_REGISTRY respected

