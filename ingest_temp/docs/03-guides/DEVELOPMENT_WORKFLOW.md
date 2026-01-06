# Development Workflow

## Overview

This document describes the development workflow for the picker optimization project, including git branching strategy, CI/CD pipelines, and feature validation.

**Goal**: Prevent breaking develop branch while allowing safe experimentation on feature branches.

---

## Git Branching Strategy (GitFlow)

### Branch Types

```
main (production)
  ↓
  Stable, production-ready code
  Deployed to production
  Protected: Requires PR + tests passing

develop (integration)
  ↓
  Validated features, production-ready
  Integration testing branch
  Protected: Requires PR + tests passing

feature/feature-name (work in progress)
  ↓
  Active development
  Can break, isolated
  Merged to develop when complete

claude/session-id (AI-assisted development)
  ↓
  Claude Code work branches
  Follows feature branch rules
  Merged via PR after review
```

### Branch Protection Rules

**main branch**:
- ✅ Require PR before merge
- ✅ Require CI tests passing
- ✅ Require code review (1 approver)
- ❌ No direct pushes

**develop branch**:
- ✅ Require PR before merge
- ✅ Require CI tests passing
- ⚠️ Optional code review
- ❌ No direct pushes

**feature/** and **claude/** branches**:
- ✅ Push freely during development
- ✅ Run CI on push (informational)
- ⚠️ Must pass CI before PR to develop

---

## Workflow Steps

### 1. Starting New Feature

```bash
# Create feature branch from develop
git checkout develop
git pull origin develop
git checkout -b feature/converter-refactoring

# Or for Claude Code sessions
git checkout -b claude/session-xyz-refactoring
```

### 2. Development Cycle

```bash
# Make changes
vim src/liewood_wave_optimizer/converters.py

# Run tests locally
pytest tests/test_converters_comprehensive.py -v

# Check coverage
pytest tests/ --cov=src/liewood_wave_optimizer --cov-report=term

# Commit changes
git add .
git commit -m "refactor: Split converters into service classes"

# Push to feature branch
git push origin feature/converter-refactoring
```

**CI Runs Automatically**:
- GitHub Actions runs tests
- Coverage checked
- Linting performed
- Results shown in GitHub

### 3. Creating Pull Request

```bash
# Push final changes
git push origin feature/converter-refactoring

# Create PR via GitHub CLI (or GitHub web interface)
gh pr create \
  --base develop \
  --title "Refactor converters into service classes" \
  --body "$(cat <<'EOF'
## Summary
- Split converters.py God class into 5 service classes
- Maintained 88% test coverage
- All tests passing

## Changes
- Created LocationParser service
- Created LocationValidator service
- Created ModuleCalculator service
- Created CoordinateCalculator service
- Created DataFrameConverter orchestration

## Testing
- All 51 converter tests pass
- Coverage: 88% (baseline maintained)
- Integration tests pass

## Checklist
- [x] Tests passing
- [x] Coverage maintained
- [x] Documentation updated
- [x] Feature registry updated
EOF
)"
```

**CI Runs on PR**:
- ✅ All STABLE feature tests
- ✅ Coverage baseline checks
- ✅ Linting
- ✅ Feature registry validation

### 4. Review & Merge

**Review Checklist**:
- [ ] CI passing (green checkmark)
- [ ] No coverage regression
- [ ] Code changes reviewed
- [ ] Documentation updated
- [ ] Feature registry updated

**Merge**:
```bash
# After approval, merge via GitHub
# Or use CLI:
gh pr merge --squash --delete-branch
```

**Post-Merge**:
```bash
# Update local develop
git checkout develop
git pull origin develop

# Delete local feature branch
git branch -d feature/converter-refactoring
```

---

## CI/CD Pipelines

### Pipeline 1: Main CI (ci.yml)

**Triggers**:
- Push to main, develop
- Push to any claude/** branch
- Pull request to main or develop

**Jobs**:
1. **Test Job**:
   - Run STABLE feature tests (critical)
   - Run full test suite
   - Check coverage baselines
   - Upload coverage report

2. **Lint Job**:
   - Run flake8 (code quality)
   - Check black formatting
   - Check isort (import sorting)

**Failure**: Blocks PR merge

### Pipeline 2: Feature Registry Validation (feature-registry-check.yml)

**Triggers**:
- Pull request to develop or main
- Manual trigger (workflow_dispatch)

**Jobs**:
1. **Validate STABLE Features**:
   - Test each STABLE feature from registry
   - Enforce coverage baselines
   - Display validation summary

**Purpose**: Ensure no regressions on validated features

### Local Pre-Commit Hook

**File**: `.githooks/pre-commit`

**Runs** (before commit):
1. Test STABLE features
2. Check coverage baselines
3. Run linting

**Blocks Commit If**:
- STABLE tests fail
- Coverage drops below baseline
- Linting errors

**Enable**:
```bash
git config core.hooksPath .githooks
chmod +x .githooks/pre-commit
```

**Bypass** (not recommended):
```bash
git commit --no-verify -m "message"
```

---

## Feature Development Process

### Test-First Development

1. **Check Feature Registry**:
   - Review FEATURE_REGISTRY_DONE.md and FEATURE_REGISTRY_INPROGRESS.md
   - Identify dependencies
   - Check coverage baselines

2. **Write Tests First**:
   ```bash
   # Create test file
   vim tests/test_new_feature.py

   # Write failing tests (TDD)
   pytest tests/test_new_feature.py -v
   # Expected: Tests fail (feature not implemented)
   ```

3. **Implement Feature**:
   ```bash
   # Implement to make tests pass
   vim src/liewood_wave_optimizer/new_feature.py

   # Run tests
   pytest tests/test_new_feature.py -v
   # Expected: Tests pass
   ```

4. **Check Coverage**:
   ```bash
   pytest tests/ --cov=src/liewood_wave_optimizer/new_feature --cov-report=term
   # Target: 80%+ coverage
   ```

5. **Update Registry**:
   ```bash
   vim FEATURE_REGISTRY_DONE.md
   vim FEATURE_REGISTRY_INPROGRESS.md
   # Add new feature as IN_PROGRESS
   # Include: module, coverage, test file, capabilities
   ```

6. **Validate Feature**:
   ```bash
   # Run all tests
   pytest tests/ -v

   # Check integration
   pytest tests/test_integration.py -v

   # Update registry to STABLE
   vim FEATURE_REGISTRY_DONE.md
   vim FEATURE_REGISTRY_INPROGRESS.md
   ```

### Refactoring Process

1. **Verify Protection**:
   ```bash
   # Check test coverage BEFORE refactoring
   pytest tests/test_converters_comprehensive.py --cov=src/liewood_wave_optimizer/converters
   # Expected: 88%+ coverage
   ```

2. **Refactor Incrementally**:
   ```bash
   # Step 1: Extract LocationParser
   vim src/liewood_wave_optimizer/converters.py
   pytest tests/test_converters_comprehensive.py -v
   git commit -m "refactor: Extract LocationParser service"

   # Step 2: Extract LocationValidator
   vim src/liewood_wave_optimizer/converters.py
   pytest tests/test_converters_comprehensive.py -v
   git commit -m "refactor: Extract LocationValidator service"

   # Continue...
   ```

3. **Validate After Each Step**:
   ```bash
   # Tests must pass after each commit
   pytest tests/test_converters_comprehensive.py -v

   # Coverage must not drop
   pytest tests/ --cov=src/liewood_wave_optimizer/converters --cov-fail-under=88
   ```

4. **Follow Safety Checklist**:
   - See `docs/processes/REFACTORING_SAFETY_CHECKLIST.md`

---

## Module-Specific Documentation

### Before Working on Module

**Read Only What's Needed**:
```bash
# Step 1: Quick overview
cat docs/modules/converters/README.md

# Step 2: Check interfaces (if integrating)
cat docs/modules/converters/interfaces.md

# Step 3: Detailed spec (if implementing)
cat docs/modules/converters/specification.md

# Step 4: Test info (if refactoring)
cat docs/modules/converters/tests.md
```

**Total Reading**: ~200-500 lines instead of 2,000+ lines

**Benefits**:
- ✅ Saves tokens (AI sessions last longer)
- ✅ Faster context loading
- ✅ Focused work
- ✅ Clear module boundaries

### Documentation Updates

**When Code Changes**:
1. Update module specification.md
2. Update interfaces.md if contracts change
3. Update tests.md if coverage changes
4. Update README.md if status changes
5. Update FEATURE_REGISTRY_DONE.md or FEATURE_REGISTRY_INPROGRESS.md if feature status changes

**Commit**:
```bash
git add docs/modules/converters/
git commit -m "docs: Update converters module documentation"
```

---

## Common Scenarios

### Scenario 1: Fix Bug

```bash
# Create bug fix branch
git checkout develop
git checkout -b fix/converter-pairing-bug

# Write failing test that reproduces bug
vim tests/test_converters_comprehensive.py
pytest tests/test_converters_comprehensive.py::test_pairing_bug -v
# Expected: Test fails (bug reproduced)

# Fix bug
vim src/liewood_wave_optimizer/converters.py

# Verify fix
pytest tests/test_converters_comprehensive.py::test_pairing_bug -v
# Expected: Test passes

# Run all tests
pytest tests/ -v

# Commit and PR
git add .
git commit -m "fix: Correct half-pallet pairing logic for edge case"
git push origin fix/converter-pairing-bug
gh pr create --base develop --title "Fix half-pallet pairing bug"
```

### Scenario 2: Add New Feature

```bash
# Create feature branch
git checkout develop
git checkout -b feature/export-reporting

# Update feature registry (IN_PROGRESS)
vim FEATURE_REGISTRY_DONE.md
vim FEATURE_REGISTRY_INPROGRESS.md

# Write tests first (TDD)
vim tests/test_export_reporting.py

# Implement feature
vim src/liewood_wave_optimizer/export_reporting.py

# Validate
pytest tests/test_export_reporting.py -v --cov=src/liewood_wave_optimizer/export_reporting

# Update registry (STABLE)
vim FEATURE_REGISTRY_DONE.md
vim FEATURE_REGISTRY_INPROGRESS.md

# Create PR
git push origin feature/export-reporting
gh pr create --base develop
```

### Scenario 3: Refactor Module

```bash
# Create refactoring branch
git checkout develop
git checkout -b refactor/converters-service-layer

# Verify protection (tests + coverage)
pytest tests/test_converters_comprehensive.py --cov=src/liewood_wave_optimizer/converters
# Expected: 88%+ coverage, all tests pass

# Refactor step-by-step
# ... (see Refactoring Process above)

# Final validation
pytest tests/ -v
pytest tests/ --cov=src/liewood_wave_optimizer --cov-report=html

# Update documentation
vim docs/modules/converters/specification.md
vim docs/modules/converters/README.md

# Create PR
git push origin refactor/converters-service-layer
gh pr create --base develop --title "Refactor converters into service classes (Priority 3)"
```

### Scenario 4: Claude Code Session

```bash
# Claude creates branch automatically
# Named: claude/session-id-description

# Claude makes changes and commits

# Claude pushes to branch
# Claude creates PR

# You review PR on GitHub:
# 1. Check CI results (must be green)
# 2. Review code changes
# 3. Check coverage report
# 4. Merge via GitHub UI or:
gh pr merge --squash --delete-branch

# Pull changes to local
git checkout develop
git pull origin develop
```

---

## Troubleshooting

### CI Failing

**Problem**: CI tests fail on PR

**Solution**:
```bash
# Pull latest develop
git checkout develop
git pull origin develop

# Merge develop into feature branch
git checkout feature/my-feature
git merge develop

# Resolve conflicts if any
# Run tests locally
pytest tests/ -v

# Push fixed version
git push origin feature/my-feature
```

### Coverage Dropped

**Problem**: Coverage below baseline

**Solution**:
```bash
# Check which lines not covered
pytest tests/ --cov=src/liewood_wave_optimizer/converters --cov-report=html

# Open htmlcov/index.html in browser
# Add tests for uncovered lines

# Verify coverage increased
pytest tests/ --cov=src/liewood_wave_optimizer/converters --cov-fail-under=88
```

### Develop Branch Broke

**Problem**: Bad merge broke develop (should not happen with CI!)

**Solution**:
```bash
# Identify last good commit
git log develop --oneline

# Revert to last good commit
git checkout develop
git revert <bad-commit-hash>
git push origin develop

# Or create hotfix branch
git checkout -b hotfix/fix-develop-break
# Fix issue
git push origin hotfix/fix-develop-break
gh pr create --base develop --title "Hotfix: Fix develop branch break"
```

---

## Running Utility Scripts

**Scripts requiring root detection** (`scripts/data/ingest_knowledge.py`, benchmarks, diagnostics):

**Important**: Scripts must be run from repo root OR with `PROJECT_ROOT` set to avoid path detection errors.

**Option 1 - Run from repo root** (recommended):
```bash
cd /home/mateusz-labecki/programowanie/picker_optimization
python scripts/data/ingest_knowledge.py
```

**Option 2 - Set PROJECT_ROOT explicitly**:
```bash
export PROJECT_ROOT=/home/mateusz-labecki/programowanie/picker_optimization
python scripts/data/ingest_knowledge.py
```

**Option 3 - Inline env var**:
```bash
PROJECT_ROOT=/home/mateusz-labecki/programowanie/picker_optimization python scripts/data/ingest_knowledge.py
```

**Verification**:
Scripts should print detected root on startup:
```
📂 PROJECT_ROOT detected as: /home/mateusz-labecki/programowanie/picker_optimization
```

**If path ends with `/app` → Bug detected** - see `docs/07-processes/PROJECT_ROOT_DETECTION.md` for troubleshooting.

---

## Best Practices

### DO ✅

- ✅ Create feature branch for each task
- ✅ Write tests before implementation (TDD)
- ✅ Commit frequently with clear messages
- ✅ Run tests locally before pushing
- ✅ Update documentation with code
- ✅ Update feature registry
- ✅ Use PR template
- ✅ Review CI results before merge
- ✅ Delete feature branches after merge

### DON'T ❌

- ❌ Push directly to main or develop
- ❌ Merge without CI passing
- ❌ Decrease coverage on STABLE features
- ❌ Skip tests ("I'll add them later")
- ❌ Commit without running tests
- ❌ Use `git commit --no-verify` (bypasses hooks)
- ❌ Force push to shared branches
- ❌ Leave stale feature branches

---

## Git Commit Message Convention

### Format

```
<type>(<scope>): <subject>

<body (optional)>

<footer (optional)>
```

### Types

- `feat`: New feature
- `fix`: Bug fix
- `refactor`: Code refactoring (no behavior change)
- `test`: Add or update tests
- `docs`: Documentation changes
- `chore`: Build, CI, dependencies
- `perf`: Performance improvements

### Examples

```bash
# Feature
git commit -m "feat(converters): Add support for new location format WW2-*"

# Bug fix
git commit -m "fix(distance-matrix): Correct chunked matrix resume logic"

# Refactoring
git commit -m "refactor(converters): Extract LocationParser service class"

# Tests
git commit -m "test(converters): Add edge case tests for Row 3 special case"

# Documentation
git commit -m "docs(modules): Create module-specific documentation structure"

# Chore
git commit -m "chore(ci): Add GitHub Actions workflow for test automation"
```

---

## Questions?

**Workflow unclear?** → Review this document
**CI failing?** → Check Troubleshooting section
**Git strategy?** → See Git Branching Strategy
**Feature validation?** → See FEATURE_REGISTRY_DONE.md and FEATURE_REGISTRY_INPROGRESS.md
**Module docs?** → See `docs/02-specifications/` (modules/ removed in 2025-11-29 restructuring)

---

**Maintained By**: Tech Lead Sessions
**Last Updated**: 2025-11-17
**Next Review**: Before each major refactoring
