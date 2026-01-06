# Development Processes & Checklists

**Purpose**: Standard operating procedures to prevent errors and maintain code quality

---

## Available Processes

### 1. Testing Checklist
**File**: `TESTING_CHECKLIST.md`

**Purpose**: Mandatory steps BEFORE writing any test code

**Use When**:
- Writing E2E tests
- Writing unit tests
- Writing integration tests
- Validating features

**Key Steps**:
1. Check Feature Registry for dependencies
2. Verify ALL dependencies installed
3. Read existing test file
4. Verify test data exists
5. Run existing tests (baseline)
6. Document test plan

**Why Important**: Prevents wasted time from missing dependencies (e.g., numba), wrong API signatures, and broken test environments

**Created**: 2025-12-07 (after numba oversight incident)

---

### 2. Refactoring Safety Checklist
**File**: `REFACTORING_SAFETY_CHECKLIST.md`

**Purpose**: Steps to safely refactor code without breaking functionality

**Use When**:
- Refactoring large modules
- Extracting classes/methods
- Applying design patterns
- Major code restructuring

**Key Protection**:
- Run tests before changes
- Make incremental changes
- Test after each change
- Document breaking changes

---

### 3. Documentation Sync Policy
**File**: `DOCUMENTATION_SYNC_POLICY.md`

**Purpose**: Keep documentation in sync with code changes

**Use When**:
- Modifying features
- Adding new functionality
- Changing APIs
- Updating configurations

**Key Principle**: Code is the source of truth, documentation follows

---

## Process Selection Guide

**I want to...**

- **Write tests** → Use `TESTING_CHECKLIST.md` ⚠️ MANDATORY
- **Refactor code** → Use `REFACTORING_SAFETY_CHECKLIST.md`
- **Update documentation** → Use `DOCUMENTATION_SYNC_POLICY.md`
- **Validate a feature** → Use `TESTING_CHECKLIST.md` first, then run tests
- **Fix a bug** → Check if tests exist, follow `REFACTORING_SAFETY_CHECKLIST.md`

---

## Critical Rules

### Rule 1: Feature Registry is Source of Truth
**Always check** `FEATURE_REGISTRY_DONE.md` and `FEATURE_REGISTRY_INPROGRESS.md` before:
- Writing tests
- Refactoring
- Making changes to features

**What it contains**:
- Dependencies (packages, modules, configs)
- Test file locations
- Last validation dates
- Known issues
- Refactoring status

### Rule 2: Test Before Change
**Never modify code** without:
- Running existing tests first (establish baseline)
- Verifying all tests pass
- Having a rollback plan

### Rule 3: Document After Change
**After modifying code**:
- Update Feature Registry
- Update relevant documentation
- Add session report if significant
- Commit with descriptive message

### Rule 4: Project root detection contract
- Env overrides: `PROJECT_ROOT` (must pass repo marker check) and `DOCS_ROOT` (must exist).
- Auto-detect: walk up from `__file__` and `cwd`, require at least 2 markers (`docs/`, `pyproject.toml`, `AGENTS.md`, `PROJECT_INDEX.md`, `FEATURE_REGISTRY_INPROGRESS.md`, `FEATURE_REGISTRY_DONE.md`).
- Never accept a subfolder like `app/` as the project root; `parents[2]` is last-resort fallback with a warning.

---

## Common Failure Patterns

### Pattern 1: Skipping Dependency Check
**Symptom**: Tests fail with import errors

**Prevention**: Use `TESTING_CHECKLIST.md` Step 2 (verify dependencies)

**Example**: Writing distance matrix tests without checking if numba is installed

### Pattern 2: Refactoring Without Tests
**Symptom**: Code breaks in production, no way to detect

**Prevention**: Use `REFACTORING_SAFETY_CHECKLIST.md` (run tests first)

**Example**: Extracting a class without running tests before and after

### Pattern 3: Outdated Documentation
**Symptom**: Documentation doesn't match actual behavior

**Prevention**: Use `DOCUMENTATION_SYNC_POLICY.md` (update docs after changes)

**Example**: Feature Registry says feature is BROKEN but it's actually STABLE

---

## Integration Between Processes

**Workflow for Feature Validation**:
1. `TESTING_CHECKLIST.md` → Prepare test environment
2. Write/run tests → Validate functionality
3. `DOCUMENTATION_SYNC_POLICY.md` → Update Feature Registry
4. Commit → Save changes

**Workflow for Refactoring**:
1. `REFACTORING_SAFETY_CHECKLIST.md` → Run tests (baseline)
2. Make incremental changes → Test after each
3. `DOCUMENTATION_SYNC_POLICY.md` → Update docs
4. Commit → Save changes

**Workflow for Bug Fix**:
1. `TESTING_CHECKLIST.md` → Find/create test that reproduces bug
2. `REFACTORING_SAFETY_CHECKLIST.md` → Fix code safely
3. Verify test now passes
4. `DOCUMENTATION_SYNC_POLICY.md` → Update if needed
5. Commit → Save fix

---

## Maintenance

**Review Schedule**: Quarterly or after major incidents

**Update Triggers**:
- New common failure pattern discovered
- Process proves ineffective
- New tool/framework added to project
- Team feedback

**Last Updated**: 2025-12-07
**Next Review**: 2026-03-07 (3 months)

---

## Related Documentation

- `FEATURE_REGISTRY_DONE.md` (root) - Source of truth for stable/deprecated/broken
- `FEATURE_REGISTRY_INPROGRESS.md` (root) - Source of truth for active development
- `docs/06-session-reports/` - Historical record of development sessions
- `docs/05-analysis/` - Technical analysis and design documents

---

**Remember**: These processes exist because mistakes were made. Learn from them!
