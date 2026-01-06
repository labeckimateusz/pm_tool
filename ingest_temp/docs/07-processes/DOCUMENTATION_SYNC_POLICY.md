# Documentation Sync Policy

**Version:** 1.0
**Date:** 2025-11-25
**Status:** Active

---

## 1. Purpose

To prevent "documentation drift" where the codebase evolves but documentation remains outdated. Accurate documentation is critical for our AI-assisted development workflow.

---

## 2. Source of Truth Hierarchy

When conflicts arise, this hierarchy dictates which source is trusted:

1.  **`FEATURE_REGISTRY_DONE.md` / `FEATURE_REGISTRY_INPROGRESS.md`** (Tier 1): The absolute truth for Feature Status (Stable/In-Progress).
2.  **Code / Tests** (Tier 1): The actual behavior of the system.
3.  **`README.md`** (Tier 2): High-level entry point and navigation.
4.  **`docs/02-specifications/architecture/*.md`** (Tier 3): Design and patterns.
5.  **`docs/06-project-management/development-plan.md`** (Tier 4): Historical roadmap (often lags implementation).

**Rule:** If `DEVELOPMENT_PLAN.md` says "Planned" but the registries say "Stable", the feature is **Stable**.

---

## 3. Update Triggers & Checklists

Documentation **MUST** be updated during these events:

### Trigger A: Feature Completion
*   [ ] Update `FEATURE_REGISTRY_DONE.md` or `FEATURE_REGISTRY_INPROGRESS.md`: Mark as STABLE, add test coverage stats.
*   [ ] Update `README.md`: Add to "Quick Links" if it's a major module.
*   [ ] Update `DEVELOPMENT_PLAN.md`: Mark sprint/deliverable as Complete.

### Trigger B: Refactoring
*   [ ] Update `docs/02-specifications/architecture/SERVICE_LAYER_MIGRATION.md`: Update Status Matrix.
*   [ ] Update Docstrings: Ensure code reflects new logic.

### Trigger C: New Environment Variable / Config
*   [ ] Update `README.md`: Add to Configuration section.
*   [ ] Update `config/warehouse_setup.yaml` comments.

---

## 4. Monthly Review Process

**Who:** Tech Lead (AI) + Product Owner (Human)
**When:** First Monday of every month.

**Agenda:**
1.  **Registry Audit**: Do the registries match `git status`?
2.  **Dead File Hunt**: Are there `.md` files for cancelled features? -> **Archive them.**
3.  **Plan Sync**: Does `DEVELOPMENT_PLAN.md` reflect reality?
4.  **Link Check**: Do links in `README.md` still work?

---

## 5. AI Agent Directives

*   **Gemini (Engineer)**: You are responsible for updating the appropriate registry immediately after merging a feature.
*   **Claude (Tech Lead)**: You are responsible for auditing `DEVELOPMENT_PLAN.md` during sprint planning.
*   **Pre-Commit Hook**: (Proposed) A hook that warns if `src/` changes without corresponding `docs/` changes.
