# Testing Checklist - Critical Steps Before Writing Tests

**Purpose**: Prevent wasted effort and ensure tests run correctly on first attempt

**Created**: 2025-12-07 (after numba dependency oversight)

---

## ⚠️ MANDATORY PRE-TEST CHECKLIST

**CRITICAL RULE**: Complete ALL steps BEFORE writing any test code.

### Step 1: Check Feature Registry for Dependencies

**What**: Read the feature's entry in `FEATURE_REGISTRY_DONE.md` and `FEATURE_REGISTRY_INPROGRESS.md`

**Why**: Feature Registry documents all dependencies, test files, and validation status

**How**:
```bash
# Find the feature
grep "FEAT-00X" FEATURE_REGISTRY_DONE.md
grep "FEAT-00X" FEATURE_REGISTRY_INPROGRESS.md

# Read the full entry including Dependencies section
```

**Look For**:
- ✅ **Dependencies** section - lists all required packages/modules
- ✅ **Test Coverage** - shows existing test file location
- ✅ **Last Validated** - when tests last ran successfully
- ✅ **Status** - STABLE/IN_PROGRESS/BROKEN
- ✅ **Recent Changes** - what was modified recently

**Example** (FEAT-004):
```markdown
**Dependencies**:
- `converters.py` (location coordinates)
- `config/warehouse_setup.yaml` (aisle distances)
- `numba` (optional - auto-detects and upgrades performance)
```

**Action**: Note all dependencies for Step 2

---

### Step 2: Verify All Dependencies Are Installed

**What**: Check that every dependency from Step 1 is installed in the environment

**Why**: Missing dependencies cause test failures and waste time

**How**:
```bash
# Activate environment first
conda activate picker_optimization

# Check Python packages
pip list | grep <package_name>

# For critical dependencies, test import
python -c "import numba; print(f'✅ numba {numba.__version__}')"
```

**Common Dependencies to Check**:
- `numba` - JIT compilation (FEAT-004)
- `pandas` - data processing
- `numpy` - numerical operations
- `pytest` - test framework
- `streamlit` - UI framework
- `ortools` - optimization (FEAT-011, FEAT-012)

**Action**: Install any missing dependencies BEFORE proceeding

**Example**:
```bash
# If numba is missing:
pip install numba

# Verify installation:
python -c "import numba; print(numba.__version__)"
```

---

### Step 3: Read Existing Test File (If It Exists)

**What**: Examine the existing test file from Feature Registry

**Why**:
- Understand current test patterns
- See API signatures actually in use
- Learn about test data requirements
- Avoid duplicating tests

**How**:
```bash
# From Feature Registry, find test file location
# Example: **Test File**: `tests/test_distance_matrix_coverage.py`

# Read the test file
cat tests/test_distance_matrix_coverage.py | head -100
```

**Look For**:
- ✅ Import statements (shows dependencies)
- ✅ Fixture definitions (test data setup)
- ✅ API method signatures (correct parameter names)
- ✅ Test data locations (files, directories)
- ✅ Expected behaviors (what should pass/fail)

**Action**: Note the test patterns to follow

---

### Step 4: Verify Test Environment Setup

**What**: Ensure test data and configuration files exist

**Why**: Tests need real or mock data to run

**How**:
```bash
# Check for test data directory
ls -la data/test_data/

# Check for test resources
ls -la tests/fixtures/

# Check for required config files
ls -la config/
ls -la src/liewood_wave_optimizer/resources/
```

**Common Issues**:
- Missing test data files
- Missing configuration YAML files
- Missing reference CSV files

**Action**: Create missing test data or use existing production data

---

### Step 5: Run Existing Tests First

**What**: Run the current test suite BEFORE writing new tests

**Why**:
- Verify environment is working
- Establish baseline (all tests should pass)
- Catch environment issues early

**How**:
```bash
# Run specific test file
pytest tests/test_distance_matrix_coverage.py -v

# Or run all tests
pytest tests/ -v
```

**Expected Result**: All existing tests should pass

**If Tests Fail**:
- ❌ DO NOT proceed to write new tests
- ✅ Fix environment/dependency issues first
- ✅ Check Feature Registry "Last Validated" date
- ✅ Ask user if test failures are expected

---

### Step 6: Document Test Plan

**What**: Write down what you're going to test BEFORE coding

**Why**: Clarifies scope, prevents over-testing or under-testing

**How**: Create a simple checklist:
```markdown
## Test Plan for [Feature Name]

**Feature**: FEAT-00X
**Goal**: Validate [specific functionality]

**Tests to Write**:
1. [ ] Test basic functionality
2. [ ] Test edge cases (empty input, invalid data)
3. [ ] Test integration with dependencies
4. [ ] Test error handling
5. [ ] Test performance (if applicable)

**Test Data Needed**:
- File 1: location.csv
- File 2: orders.xlsx

**Expected Runtime**: < 5 minutes
```

**Action**: Share plan with user if unclear

---

## ❌ Common Mistakes to Avoid

### Mistake 1: Writing Tests Without Checking Feature Registry
**Problem**: Missing dependencies, wrong API signatures, duplicate tests

**Solution**: ALWAYS read Feature Registry first

### Mistake 2: Assuming Dependencies Are Installed
**Problem**: Tests fail with import errors

**Solution**: Explicitly verify ALL dependencies before writing tests

### Mistake 3: Not Running Existing Tests First
**Problem**: Writing tests in broken environment

**Solution**: Baseline test run establishes working environment

### Mistake 4: Using Deprecated API Methods
**Problem**: Tests use old method signatures from outdated examples

**Solution**: Check existing test file for current API usage

### Mistake 5: Testing Without Test Data
**Problem**: Tests can't run without proper fixtures

**Solution**: Verify test data exists or create it first

---

## ✅ Checklist Summary

Before writing ANY test code:

- [ ] **Step 1**: Read Feature Registry entry (find dependencies)
- [ ] **Step 2**: Verify ALL dependencies installed (`pip list`, `import`)
- [ ] **Step 3**: Read existing test file (learn patterns)
- [ ] **Step 4**: Verify test data/config exists
- [ ] **Step 5**: Run existing tests (establish baseline)
- [ ] **Step 6**: Document test plan (clarify scope)

**Only after ALL checkboxes complete**: Start writing test code

---

## Real Example: FEAT-004 Distance Matrix

**Correct Process** (what should have happened):

1. ✅ Read feature registries → Found `numba` in dependencies
2. ✅ Check: `pip list | grep numba` → **MISSING!**
3. ✅ Install: `pip install numba`
4. ✅ Verify: `python -c "import numba; print(numba.__version__)"` → **0.62.1**
5. ✅ Read: `tests/test_distance_matrix_coverage.py` → See API signatures
6. ✅ Run: `pytest tests/test_distance_matrix_coverage.py` → All pass
7. ✅ Write new tests with correct environment

**What Actually Happened** (incorrect):

1. ❌ Skipped Feature Registry check
2. ❌ Wrote tests without verifying dependencies
3. ❌ Ran tests → Import error: `No module named 'numba'`
4. ❌ Had to stop, install numba, re-run tests
5. ❌ Wasted time and created confusion

**Lesson**: Following the checklist saves time and prevents errors

---

## Integration with Other Processes

**Related Documents**:
- `FEATURE_REGISTRY_DONE.md` / `FEATURE_REGISTRY_INPROGRESS.md` - Source of truth for dependencies
- `REFACTORING_SAFETY_CHECKLIST.md` - For code changes before tests
- `DOCUMENTATION_SYNC_POLICY.md` - For updating docs after tests

**When to Use This Checklist**:
- Before writing E2E tests
- Before writing unit tests
- Before writing integration tests
- Before validating features
- Before creating test suites

**When NOT to Use**:
- Fixing existing tests (dependencies already verified)
- Running tests only (not writing new ones)
- Documentation work (no test code)

---

## Updates and Maintenance

**Last Updated**: 2025-12-07
**Last Validated**: 2025-12-07 (created after numba issue)
**Next Review**: When a similar dependency issue occurs

**Update Triggers**:
- New common dependency added to project
- New test pattern emerges
- Another dependency oversight occurs

---

**Remember**: The 5 minutes spent on this checklist saves hours of debugging!
