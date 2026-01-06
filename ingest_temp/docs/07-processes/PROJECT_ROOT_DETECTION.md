# Project Root Detection

**Purpose**: Document the contract for how scripts detect the repository root to prevent path detection bugs.

**Context**: Bug fix 2025-12-25 - `_find_project_root()` incorrectly returned `base/app` instead of repo root, breaking vector database reindexing.

---

## Project Root Detection Contract

**Core Principle**: PROJECT_ROOT defines the repository root (never `app/`).

**Hard Rules**:
- `app/` is NOT and MUST NOT be treated as a project root.
- Path detection must validate that detected paths contain expected markers.
- Scripts depending on root detection must document their requirements.

**Detection Order** (priority from highest to lowest):

1. **PROJECT_ROOT env var** (manual override)
   - Validated: must contain `docs/` directory
   - Warning emitted if validation fails
   - Example: `export PROJECT_ROOT=/path/to/picker_optimization`

2. **Walk up from script location** (`__file__`)
   - Search parents for repo markers
   - Preferred for consistency

3. **Walk up from current working directory** (`cwd`)
   - Fallback for interactive execution
   - Less reliable (depends on where script is run)

4. **Fallback with warning**
   - Uses `Path(__file__).parents[2]` as last resort
   - Emits warning to stderr
   - Indicates path detection failure

**Repository Markers Used**:
- `docs/` directory (primary marker)
- `src/` directory (secondary)
- `pyproject.toml` or `setup.py` (package marker)

**DOCS_ROOT Behavior**:
- Separate env var for docs-only override
- Defaults to `PROJECT_ROOT/docs`
- Validated: must exist and be readable
- Used by: ingestion scripts, documentation generators

**Why This Matters**:
Required for reliable vector database reindexing. Incorrect root detection causes scripts to:
- Ingest wrong files
- Generate incorrect relative paths
- Fail to find configuration files
- Break in Docker/CI environments

---

## Script Usage Requirements

**Scripts using root detection** (`scripts/data/ingest_knowledge.py`, etc.):

**Option 1 - Run from repo root** (recommended):
```bash
cd /path/to/picker_optimization
python scripts/data/ingest_knowledge.py
```

**Option 2 - Set PROJECT_ROOT explicitly**:
```bash
export PROJECT_ROOT=/path/to/picker_optimization
python scripts/data/ingest_knowledge.py
```

**Option 3 - Inline env var**:
```bash
PROJECT_ROOT=/path/to/picker_optimization python scripts/data/ingest_knowledge.py
```

**Verification**:
Scripts should print detected root on startup:
```
📂 PROJECT_ROOT detected as: /path/to/picker_optimization
```

If path ends with `/app` → **BUG** - report immediately.

---

## Agent Safeguards

**For AI coding agents** (Claude Code, Codex, etc.):

- Agents MUST NOT introduce path heuristics that depend on `app/` as root.
- Changes to `_find_project_root()` logic require updating this contract.
- Test coverage required: `tests/test_project_root_detection.py`

**Testing**:
```bash
# Regression test for correct root detection
pytest tests/test_project_root_detection.py -v
```

---

## Bug History

**2025-12-25 - Reindexing Failure**:
- **Root Cause**: `_find_project_root()` checked `base/app` and returned wrong path
- **Symptom**: Vector DB ingestion failed, paths incorrect
- **Fix**: Removed `base/app` checking, added validation
- **Prevention**: This contract + regression test

**Files Changed**:
- `scripts/data/ingest_knowledge.py` - fixed detection logic
- `tests/test_project_root_detection.py` - added regression test
- `app/src/` - removed duplicate package (confused detection)

**Commits**:
- `b8805f0` - test(paths): prevent project root detection regression
- `1c313c6` - fix(reindex): correct _find_project_root logic (preserve env var override)

---

**Version**: 1.0
**Last Updated**: 2025-12-25
**Owner**: Tech Lead
