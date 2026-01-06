# Core Workflow & Procedure Summary

**Status**: MANDATORY
**Purpose**: Concise guide to the project's "Feature Registry First" development workflow.
**Target Audience**: Developers, Tech Leads, AI Agents.

---

## 🔄 The Golden Cycle

All development follows this strict cycle to ensure consistency, prevent regressions, and maintain the "Single Source of Truth".

```mermaid
graph TD
    A[START: Read Feature Registry] --> B[Tech Lead Pre-Analysis]
    B --> C{Approved?}
    C -- No --> B
    C -- Yes --> D[Implementation Code + Tests]
    D --> E[UPDATE Feature Registry FIRST]
    E --> F[Cascade Documentation Updates]
    F --> G[DONE]
```

---

## 1️⃣ The Single Source of Truth
**Files**: `FEATURE_REGISTRY_DONE.md`, `FEATURE_REGISTRY_INPROGRESS.md` (Root)

*   **Rule**: These files are the absolute authority. If they conflict with other docs, **the Registry is correct**.
*   **Contains**: Feature Status (`STABLE`, `IN_PROGRESS`), Test Coverage, Last Validated Date, Protection Levels.
*   **Action**: Always check both *before* touching any code.

---

## 2️⃣ Tech Lead Pre-Analysis (The Gatekeeper)
**File**: `.claude/TECH_LEAD_MANDATORY_PROCEDURE.md`

Before recommending or writing code, you **MUST** complete these checkpoints:

1.  **Check Registry**: Is the module `STABLE` or `PROTECTED`? (If yes, stop and ask).
2.  **Performance Search**: Search `docs/` for "numba", "speedup", "jit". (Don't break the 333x optimization!).
3.  **Branch Check**: Is there an existing refactoring branch?
4.  **Code Audit**: Read the actual file header and imports (don't just count lines).
5.  **Output**: Produce an **Evidence Summary** for user approval.

---

## 3️⃣ The Document Update Cascade (The Cleanup)
**File**: `.claude/DOCUMENT_UPDATE_CASCADE_PROCEDURE.md`

After code changes are verified (tests pass), update documentation in this **EXACT ORDER**:

1.  **Level 1 (CRITICAL):** Update `FEATURE_REGISTRY_DONE.md` or `FEATURE_REGISTRY_INPROGRESS.md` **FIRST**.
    *   *Update: Status, Last Modified, Validation Date, Coverage.*
2.  **Level 2:** Feature Spec (`docs/02-specifications/features/`) - *If behavior changed.*
3.  **Level 3:** Architecture Docs (`docs/02-specifications/architecture/`) - *If patterns changed.*
4.  **Level 4:** Algorithm Specs - *If math/logic changed.*
5.  **Level 5:** Analysis Reports - *If performance/optimization work done.*
6.  **Level 6:** API Docs - *If public interface changed.*
7.  **Level 7:** Project Index - *If new files created.*
8.  **Level 8:** Docs Index - *If new docs added.*

---

## ⚡ Summary Checklist

- [ ] **Read** `FEATURE_REGISTRY_DONE.md` and `FEATURE_REGISTRY_INPROGRESS.md` before starting.
- [ ] **Performed** Pre-Analysis (checked for Numba/Optimizations).
- [ ] **Implemented** changes with tests.
- [ ] **Updated** the appropriate feature registry immediately after success.
- [ ] **Followed** the Cascade to update other docs.
