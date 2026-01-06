# PR Checklist – NiceGUI Changes

This checklist MUST be completed for any pull request that touches NiceGUI UI code.

---

## 1. Scope Declaration

- [ ] This PR modifies NiceGUI UI code
- [ ] Affected files are listed explicitly
- [ ] FEATURE_REGISTRY entries reviewed

---

## 2. Select & Input Rules

- [ ] All `ui.select` options use `{value: label}`
- [ ] All select values are `str`
- [ ] Validation checks against `options.keys()`
- [ ] No `{label: value}` mappings introduced

---

## 3. Event Handling

- [ ] `on_change` handlers update state only
- [ ] No UI elements created inside handlers
- [ ] UI updates triggered via `refresh()`

---

## 4. Lifecycle & State

- [ ] No snapshot state introduced
- [ ] Dynamic data accessed via `provider_factory()`
- [ ] UI works after Generate / Benchmark without reload

---

## 5. Provider Boundary

- [ ] Providers handle normalization and IDs
- [ ] UI does not implement domain filtering
- [ ] Stable features not modified

---

## 6. Error Handling & Logging

- [ ] No broad `try/except` around widgets
- [ ] DEBUG logs added where needed
- [ ] No swallowed exceptions

---

## 7. Tests

- [ ] Logic-level tests added/updated
- [ ] Tests cover select validation or option conversion
- [ ] Snapshot/refresh behavior tested if applicable

---

## 8. Manual Smoke Test

Performed manually:
- [ ] Generate → UI updates
- [ ] Dropdown chains populate correctly
- [ ] No `Invalid value` errors
- [ ] Benchmark sources visible

---

## 9. Review Summary

- [ ] Change summary added
- [ ] Risks/edge cases documented

---

## Merge Gate

PR MUST NOT be merged unless all boxes above are checked.

