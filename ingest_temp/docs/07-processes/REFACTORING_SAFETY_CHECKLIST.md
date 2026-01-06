# Refactoring Safety Checklist for Critical Modules

This document provides a mandatory checklist for refactoring critical, high-risk modules such as `distance_matrix.py` and `converters.py`. The primary goal of refactoring is to improve code structure **without changing its external behavior**.

---

## Phase 1: Pre-Refactoring Checklist

This phase is about preparation and creating a safety net. **Do not write any refactoring code until all items in this phase are checked.**

### 🛡️ Test Coverage & Characterization
- [ ] **Coverage Target Met**: The module to be refactored has at least **80% unit test coverage**.
  - Run command: `pytest --cov=src/liewood_wave_optimizer/{path_to_module} --cov-report=term`
- [ ] **Edge Cases Documented**: All known edge cases, business rules, and error conditions are documented in `docs/specifications/testing/`.
- [ ] **Characterization Test Created**: A "golden file" test exists that locks down the output of the main function(s) for a representative input. (e.g., `test_convert_layout_operations_to_main_characterization`).
- [ ] **All Tests Passing**: The entire test suite for the module passes before any changes are made.
  - Run command: `pytest tests/test_{module_name}.py`

### 📚 Documentation
- [ ] **Behavior Documented**: The *current* behavior of the module is clearly documented. What does it do? What are its inputs and outputs?
- [ ] **API Contract Specified**: The public API (functions, classes, and their signatures) is defined. The refactoring must not break this contract.

### 📦 Git & Environment
- [ ] **New Git Branch Created**: A new branch has been created specifically for this refactoring effort.
  - Branch name convention: `refactor/{module-name}-{brief-description}`
  - Example: `git checkout -b refactor/converters-strategy-pattern`
- [ ] **Main Branch Synced**: Your local `develop` or `main` branch is up-to-date with the remote repository.
- [ ] **Protection Hooks Enabled**: The `pre-commit` hook for running protection tests is installed and active.

### 🧠 Planning
- [ ] **Refactoring Goal Defined**: The specific goal is written down (e.g., "Extract pairing logic into a separate class," "Apply Strategy pattern to calculation methods"). This is not the place for "fix bugs" or "add features."
- [ ] **Rollback Plan Ready**: You know how to revert your changes if something goes wrong.
  - Command: `git reset --hard HEAD` or `git checkout -- .`

---

## Phase 2: During Refactoring Checklist

This phase is about making small, incremental changes while constantly verifying behavior.

### 🔄 Incremental Workflow
- [ ] **Make One Small Change**: Make the smallest possible logical change (e.g., extract one method, rename one variable, create one new class).
- [ ] **Run Tests Immediately**: After the small change, run the entire test suite for the module.
  - Run command: `pytest tests/test_{module_name}.py`
- [ ] **Commit If Tests Pass**: If all tests pass, commit the change with a clear, atomic commit message.
  - Example: `git commit -m "refactor(converters): Extract _is_pairable_location helper method"`
- [ ] **Revert If Tests Fail**: If any test fails, **revert the change immediately**. Do not try to "fix the test." The test is telling you that the behavior changed. Understand why, then attempt a different small change.
- [ ] **Repeat**: Continue this cycle of small change -> test -> commit/revert.

### 🚫 What NOT To Do
- [ ] **DO NOT** add new features.
- [ ] **DO NOT** fix bugs (unless the refactoring is impossible without it, in which case it should be a separate, preceding commit).
- [ ] **DO NOT** change the public API contract.
- [ ] **DO NOT** leave failing tests commented out.
- [ ] **DO NOT** make large, sweeping changes across multiple files in one go.

---

## Phase 3: Post-Refactoring Checklist

This phase is about final verification before merging.

### ✔️ Final Verification
- [ ] **Full Test Suite Pass**: The *entire* project test suite passes, not just the tests for the refactored module.
  - Run command: `pytest`
- [ ] **Characterization Test Pass**: The "golden file" test still passes, proving the external behavior is identical.
- [ ] **Coverage Maintained**: Test coverage for the module is still at or above the 80% target.
  - Run command: `pytest --cov=src/liewood_wave_optimizer/{path_to_module}`
- [ ] **No New Linter Errors**: The code adheres to project style guides.
  - Run command: `ruff check .` (or other project linter)

### 🤝 Integration & Review
- [ ] **Manual Verification**: If applicable, run the application (e.g., the Streamlit UI) and manually check that the functionality related to the refactored module still works as expected.
- [ ] **Performance Check**: If performance is critical for the module, run a simple benchmark to ensure the refactoring has not introduced a significant regression.
- [ ] **Pull Request Created**: A Pull Request is opened, linking to the refactoring plan/goal.
- [ ] **Code Reviewed**: Another developer or agent has reviewed the changes.
- [ ] **Documentation Updated**: Any internal documentation, diagrams, or docstrings affected by the structural changes have been updated.
