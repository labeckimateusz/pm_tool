# Testing Guide - Picker Optimization System

**Date**: 2025-11-10
**Status**: ✅ Active

---

## Overview

This document describes the testing strategy, coverage system, and best practices for the Picker Optimization project.

---

## Quick Start

### Prerequisites
- Project must be installed in editable mode: `pip install -e .`

### Run All Tests

```bash
# Simple run from the project root
pytest

# With coverage report in the terminal
pytest --cov=src/liewood_wave_optimizer

# To generate a detailed HTML report
pytest --cov=src/liewood_wave_optimizer --cov-report=html
```

### View Coverage Report

```bash
# After generating the HTML report:
open htmlcov/index.html  # macOS
xdg-open htmlcov/index.html  # Linux
```

---

## Test Organization

### Test Structure

All tests are located in the top-level `tests/` directory, mirroring the structure of the `src/liewood_wave_optimizer/` package.

```
picker_optimization/
├── src/
│   └── liewood_wave_optimizer/
│       ├── data/
│       └── optimization/
└── tests/
    ├── conftest.py                          # Shared fixtures
    ├── test_converters.py                   # Mirrors src/.../data/converters.py
    ├── test_distance_matrix_builder.py      # Mirrors src/.../optimization/distance_matrix_builder.py
    └── ...
```

### Test Categories (Markers)

We use pytest markers to categorize tests. These are defined in `pytest.ini`.

```python
@pytest.mark.unit
def test_fast_unit_test():
    """Fast, isolated unit test"""
    pass

@pytest.mark.integration
def test_with_dependencies():
    """Integration test with real dependencies"""
    pass

@pytest.mark.slow
def test_optimization_with_large_dataset():
    """Slow test (>1s), optimization with real data"""
    pass
```

### Run Specific Test Categories

```bash
# Run only unit tests (fast)
pytest -m unit

# Run integration tests
pytest -m integration

# Run all tests except the slow ones
pytest -m "not slow"
```

---

## Coverage Standards

### Coverage Targets

| Module | Target | Priority |
|--------|--------|----------|
| `src/liewood_wave_optimizer/data/` | 90% | P0 (Critical) |
| `src/liewood_wave_optimizer/optimization/` | 85% | P0 (Critical) |
| `src/liewood_wave_optimizer/integration/` | 70% | P2 (Medium) |
| **Overall Project** | **80%** | **P0** |

### Coverage Configuration

Coverage is configured in `pytest.ini`:

```ini
[pytest]
addopts = --cov=src/liewood_wave_optimizer --cov-report term-missing
testpaths = tests
markers =
    unit: fast, isolated unit tests
    integration: tests with real dependencies
    slow: slow running tests
```

**What's Covered:**
- ✅ All production code in `src/liewood_wave_optimizer/`.

**What's Excluded:**
- ❌ Test files (`tests/`).
- ❌ App files (`app/`).
- ❌ Scripts (`scripts/`).

---

## Writing Good Tests

### Test Structure: AAA Pattern

```python
def test_location_conversion_with_blocked_location():
    # ARRANGE - Set up test data
    converter = LocationConverter()
    location_id = "WW1-04-A-041"

    # ACT - Execute the function under test
    is_blocked, exception_type = converter.is_location_blocked(location_id)

    # ASSERT - Verify expected behavior
    assert is_blocked is True
    assert exception_type == "hydrant"
```

### Use Fixtures for Setup

Fixtures are defined in `tests/conftest.py` for project-wide use.

```python
# In tests/conftest.py
@pytest.fixture
def sample_locations_df():
    """Provides a sample DataFrame of locations."""
    # ... create and return df

# In a test file
def test_with_fixture(sample_locations_df):
    assert not sample_locations_df.empty
```

### Parametrize for Multiple Cases

```python
@pytest.mark.parametrize("location_id,expected_blocked", [
    ("WW1-04-A-041", True),   # Known blocked location
    ("WW1-04-A0-041", True),  # Cross-level blocking
    ("WW1-03-A-001", False),  # Valid location
])
def test_blocking_validation(location_id, expected_blocked, converter):
    is_blocked, _ = converter.is_location_blocked(location_id)
    assert is_blocked == expected_blocked
```

### Mock External Dependencies

```python
from unittest.mock import Mock, patch

def test_oracle_export_with_mocked_db():
    with patch('liewood_wave_optimizer.integration.oracle_writer.cx_Oracle.connect') as mock_connect:
        mock_conn = Mock()
        mock_connect.return_value = mock_conn

        # Test export logic without real database
        result = export_to_oracle(data)

        assert mock_conn.commit.called
```

---

## Troubleshooting

### "ModuleNotFoundError: No module named 'liewood_wave_optimizer'"

**Problem:** You are trying to run `pytest` but the test runner cannot find the project's source code.

**Solution:** You **must** install the project in "editable mode" first. This creates a link between your environment and the source code in the `src/` directory.

Run this command from the project's root directory:
```bash
pip install -e .
```
This only needs to be done once after cloning the repository or when dependencies in `pyproject.toml` change.

### Coverage Shows 0%

**Problem:** No coverage data is generated.

**Solution:** Ensure `pytest-cov` is installed (`pip install pytest-cov`) and that the `--cov` flag in your command points to the correct source directory:
```bash
pytest --cov=src/liewood_wave_optimizer
```

### Slow Test Suite

**Problem:** Tests take too long for a quick check.

**Solution:** Run only the fast `unit` tests by using markers:
```bash
pytest -m unit
```

---

## Best Practices

- ✅ Write tests before committing new features.
- ✅ Aim for 80%+ overall coverage.
- ✅ Use descriptive test names (`test_converts_blocked_location_correctly`).
- ✅ Test edge cases (empty input, None, invalid data).
- ✅ Use fixtures for shared setup (`tests/conftest.py`).
- ✅ Mock external dependencies (e.g., database connections, file I/O).
- ✅ Run `pytest` from the project root directory.

---

**For questions, contact Tech Lead or consult @test-agent**
