# Documentation Audit Report (2025-11-22)

**Auditor:** Gemini (Tech Lead Persona)
**Scope:** Project Documentation vs. Codebase Reality
**Status:** ⚠️ Action Required

## 1. Executive Summary

The documentation structure is generally robust, following a comprehensive "Documentation-as-Code" approach. However, major refactoring and file movements have left the root `README.md` and `FEATURE_REGISTRY_DONE.md` / `FEATURE_REGISTRY_INPROGRESS.md` partially outdated. Specifically, directory paths for documentation have changed, and the application entry points described in the guides no longer match the actual file structure.

## 2. Critical Issues (Broken Links & Paths)

### 2.1. Broken Documentation Links in `README.md`
The `README.md` file references legacy directory structures that no longer exist.

| Reference in README | Actual Path | Status |
|---------------------|-------------|--------|
| `docs/1_project/PROJECT_GUIDE.md` | `docs/project_management/PROJECT_GUIDE.md` | ❌ Broken |
| `docs/1_project/DEVELOPMENT_PLAN.md` | `docs/project_management/DEVELOPMENT_PLAN.md` | ❌ Broken |
| `docs/1_project/DATA_MODEL.md` | `docs/specifications/database/` (likely) | ❌ Broken |
| `docs/1_project/GIT_WORKFLOW.md` | `docs/guides/git_workflow.md` (or similar) | ❌ Broken |
| `docs/2_specs/features/...` | `docs/specifications/features/...` | ❌ Broken |

**Action:** Bulk update all links in `README.md` to reflect the current flat structure in `docs/`.

### 2.2. Missing Application Entry Point
The `README.md` "Quick Start" section instructs users to run a file that does not exist.

- **Instruction:** `streamlit run app/streamlit_app.py`
- **Reality:** File `app/streamlit_app.py` does not exist.
- **Correct Files:** `app/user_ui.py` and `app/admin_ui.py`.

**Action:** Update `README.md` and `FEATURE_REGISTRY_DONE.md` / `FEATURE_REGISTRY_INPROGRESS.md` to point to `app/user_ui.py` (User UI) and `app/admin_ui.py` (Admin UI).

## 3. Structural Inconsistencies

### 3.1. Source Code Tree in `README.md`
The "Project Structure" tree in `README.md` is outdated and misses key architectural components.

- **Missing Modules:** `domain`, `events`, `resources`, `wave_planning`.
- **Implication:** New developers might miss the Domain-Driven Design (DDD) and Event-Driven Architecture (EDA) components recently added.

### 3.2. Feature Registry vs. Specifications Mismatch
There is a conflict in Feature ID assignment.

- **FEATURE_REGISTRY_DONE.md / FEATURE_REGISTRY_INPROGRESS.md**: Lists **FEAT-012** as "Picker Optimization Facade".
- **docs/specifications/features/**: Contains `FEAT-012-export-reporting.md`.
- **Missing Spec**: There is no specification file for the Facade pattern in the features directory.

### 3.3. Feature Registry "Streamlit UI" Path
- **FEATURE_REGISTRY_DONE.md / FEATURE_REGISTRY_INPROGRESS.md**: Lists `ui/streamlit_app.py`.
- **Reality**: Directory is `app/`, not `ui/`.

## 4. Recommendations

1.  **Update README.md (High Priority):**
    - Fix all `docs/` links.
    - Update the file tree to show `domain`, `events`, and `wave_planning`.
    - Correct the `streamlit run` commands to use `app/user_ui.py`.

2.  **Clean up FEATURE_REGISTRY_DONE.md / FEATURE_REGISTRY_INPROGRESS.md:**
    - Rename the "Streamlit UI" module path to `app/user_ui.py`.
    - Resolve the FEAT-012 conflict (assign a new ID to Facade or Export Reporting).

3.  **Standardize Entry Points:**
    - Ensure `Dockerfile` and `README.md` agree on the primary entry point (currently they do align on `app/user_ui.py` in Docker, but README text is wrong).

4.  **Verify "1_project" and "2_specs" Deletion:**
    - Confirm these folders are fully migrated and removed from all other documentation references, not just README.
