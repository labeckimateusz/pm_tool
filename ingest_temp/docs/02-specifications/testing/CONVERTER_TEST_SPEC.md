# Converter Test Specification

## 1. Overview

**Target**: Achieve **80%+** unit test coverage on `src/liewood_wave_optimizer/data/converters.py` before any refactoring begins.

**Framework**: `pytest`

**Goal**: To create a comprehensive test suite that locks down the current behavior of `LocationConverter`, including all its business logic, edge cases, and error handling. This suite will act as a safety net during refactoring.

---

## 2. Test Suite Structure

Tests will be organized into classes corresponding to the `LocationConverter` class.

-   `TestLocationConverterInitialization`: Tests for the constructor and config loading.
-   `TestLocationConverterHelpers`: Tests for smaller, helper methods.
-   `TestConvertLayoutOperationsToMain`: A comprehensive suite for the main, complex conversion method. This will be the largest and most critical test class.

---

## 3. Test Suite: `TestLocationConverterInitialization`

**File**: `tests/test_converters.py`

This class tests the constructor's ability to handle various configuration scenarios.

### Test 3.1: Successful Initialization (Happy Path)
```python
import pytest
from pathlib import Path
from unittest.mock import mock_open, patch
from src.liewood_wave_optimizer.data.converters import LocationConverter

@pytest.fixture
def mock_configs(monkeypatch):
    """Mock all config files to isolate the converter."""
    # Mock sp_class_config.yaml
    sp_class_content = """
    sp_classes:
      - name: "LIE ZBIORKA REGALY KARTONOWE"
        width_cm: 45
        places_per_module: 6
        pairing: true
    warehouses:
      WW1:
        module_length_m: 2.8
        row_range: {min: 3, max: 22}
    """
    monkeypatch.setattr("builtins.open", mock_open(read_data=sp_class_content), raising=False)

    # Mock location_exceptions.yaml
    exceptions_content = """
    location_exceptions:
      - location_id: "WW1-03-A-042"
        exception_type: "hydrant"
    """
    # Use patch to handle multiple open calls
    m = mock_open()
    m.side_effect = [
        mock_open(read_data=sp_class_content).return_value,
        mock_open(read_data=exceptions_content).return_value,
        mock_open(read_data="SP_NR,ROW_NR,PLACE_NR,CENTER_CM\nWW1-03-A-001,3,1,50.0").return_value
    ]
    monkeypatch.setattr("builtins.open", m)


def test_initialization_success(mock_configs):
    """
    P0 - CRITICAL
    Tests that the LocationConverter initializes correctly when all config files are present.
    """
    # When
    converter = LocationConverter()

    # Then
    assert converter is not None
    assert "LIE ZBIORKA REGALY KARTONOWE" in converter.sp_class_widths
    assert "WW1-03-A-042" in converter.blocked_locations
    assert len(converter.layout_main_reference) > 0
```

### Test 3.2: Missing Exceptions File
```python
def test_initialization_missing_exceptions_file(monkeypatch):
    """P1 - Tests that the converter handles a missing location_exceptions.yaml gracefully."""
    # Given: Mock other files but raise FileNotFoundError for exceptions
    sp_class_content = "sp_classes: []\nwarehouses: {}"
    layout_ref_content = "SP_NR,ROW_NR,PLACE_NR,CENTER_CM\n"

    m = mock_open()
    m.side_effect = [
        mock_open(read_data=sp_class_content).return_value,
        FileNotFoundError("exceptions file not found"),
        mock_open(read_data=layout_ref_content).return_value
    ]
    monkeypatch.setattr("builtins.open", m)

    # When
    converter = LocationConverter()

    # Then
    assert converter is not None
    assert converter.blocked_locations == {} # Should be empty
```

---

## 4. Test Suite: `TestLocationConverterHelpers`

**File**: `tests/test_converters.py`

This class tests the smaller helper and validation methods.

### Test 4.1: `is_location_blocked`
```python
@pytest.mark.parametrize("location_id, expected_blocked, expected_type", [
    ("WW1-03-A-042", True, "hydrant"),      # P0: Exact match
    ("WW1-03-A0-042", True, "hydrant"),     # P0: Cross-level match
    ("WW1-04-A-010", False, None),          # P0: Not blocked
    ("INVALID-STRING", False, None),        # P2: Invalid format
])
def test_is_location_blocked(converter, location_id, expected_blocked, expected_type):
    """
P0/P1/P2 - Tests various scenarios for checking blocked locations.
    """
    # Given a converter instance with loaded exceptions

    # When
    is_blocked, exception_type = converter.is_location_blocked(location_id)

    # Then
    assert is_blocked == expected_blocked
    assert exception_type == expected_type
```

### Test 4.2: `parse_location_id`
```python
@pytest.mark.parametrize("location_id, expected_row", [
    ("WW1-12-A-068", "12"),             # P0: Standard format
    ("-77166-WW1-17-A0-271", "17"),     # P1: DB prefix format
    ("INVALID", None),                  # P2: Invalid format
])
def test_parse_location_id(converter, location_id, expected_row):
    """
P0/P1/P2 - Tests parsing of different location ID formats."""
    # When
    parsed = converter.parse_location_id(location_id)

    # Then
    if expected_row:
        assert parsed['row'] == expected_row
    else:
        assert parsed == {}
```

---

## 5. Test Suite: `TestConvertLayoutOperationsToMain`

**File**: `tests/test_converters.py`

This is the most critical test class. It should use a "golden file" approach for characterization testing, as well as specific unit tests for business logic.

### 5.1 Characterization Test (Golden File)

**Goal**: Lock down the output of the entire `convert_layout_operations_to_main` function.

**Test Data**:
-   `tests/test_data/converter_input.csv`: A representative sample of the `qprod3.xlsx` data.
-   `tests/golden_data/converter_output.csv`: The known-good output generated from a trusted run of the current algorithm.

```python
import pandas as pd

def test_convert_layout_operations_to_main_characterization(converter):
    """
    P0 - CRITICAL
    Characterization test to ensure the output of the main conversion function does not change unexpectedly.
    """
    # Given
    input_df = pd.read_csv("tests/test_data/converter_input.csv")
    expected_output_df = pd.read_csv("tests/golden_data/converter_output.csv")

    # When
    actual_output_df = converter.convert_layout_operations_to_main(input_df)

    # Then
    # Compare the two dataframes, allowing for minor float differences
    pd.testing.assert_frame_equal(
        actual_output_df,
        expected_output_df,
        check_dtype=False,
        atol=0.01
    )
```

### 5.2 Unit Tests for Specific Logic

These tests will verify individual business rules within the main function. They should use small, targeted DataFrames as input.

#### Test 5.2.1: Cardboard Pairing Logic
```python
def test_cardboard_pairing(converter):
    """
    P0 - CRITICAL
    Tests that two sequential cardboard locations are correctly paired.
    """
    # Given
    input_data = {
        'SP_NR': ['WW1-17-A0-000', 'WW1-17-A0-001'],
        'NAME': ['LIE ZBIORKA REGALY KARTONOWE', 'LIE ZBIORKA REGALY KARTONOWE'],
        # ... other required columns
    }
    input_df = pd.DataFrame(input_data)

    # When
    result_df = converter.convert_layout_operations_to_main(input_df)

    # Then
    assert result_df.loc[0, 'PAIR_ID'] == '000+001'
    assert result_df.loc[1, 'PAIR_ID'] == '000+001'
    assert result_df.loc[0, 'CENTER_CM'] == result_df.loc[1, 'CENTER_CM']
    assert result_df.loc[0, 'LAYOUT_MAIN'] == result_df.loc[1, 'LAYOUT_MAIN']
    assert (result_df.loc[0, 'END_CM'] - result_df.loc[0, 'START_CM']) == 80
```

#### Test 5.2.2: Orphaned Cardboard Logic
```python
def test_orphaned_cardboard_reserves_full_width(converter):
    """P1 - Tests that a single cardboard location still reserves the full 80cm pair width."""
    # Given
    input_data = {
        'SP_NR': ['WW1-17-A0-001'], # 000 is missing
        'NAME': ['LIE ZBIORKA REGALY KARTONOWE'],
        # ...
    }
    input_df = pd.DataFrame(input_data)

    # When
    result_df = converter.convert_layout_operations_to_main(input_df)

    # Then
    assert (result_df.loc[0, 'END_CM'] - result_df.loc[0, 'START_CM']) == 80
```

#### Test 5.2.3: Blocked Location Assignment
```python
def test_assignment_skips_blocked_layout_main(converter_with_blocked_loc):
    """
    P0 - CRITICAL SAFETY
    Tests that the algorithm assigns to the NEXT available location if the closest is blocked.
    """
    # Given a converter where layout_main 'WW1-03-A-042' is blocked.
    # And input data that would normally map to the center of 'WW1-03-A-042'.
    input_data = {
        'SP_NR': ['WW1-03-A0-050'], # A location whose CENTER_CM is very close to the blocked one
        'NAME': ['LIE ZBIORKA PALETY'],
        # ...
    }
    input_df = pd.DataFrame(input_data)

    # When
    result_df = converter_with_blocked_loc.convert_layout_operations_to_main(input_df)

    # Then
    # The assigned location should NOT be the blocked one.
    assert result_df.loc[0, 'LAYOUT_MAIN'] != 'WW1-03-A-042'
```

#### Test 5.2.4: Vertical Stacking Inheritance
```python
def test_vertical_stack_inherits_position(converter):
    """P1 - Tests that A1-A4 levels inherit the position from their A0 base."""
    # Given
    input_data = {
        'SP_NR': ['WW1-17-A0-000', 'WW1-17-A1-000', 'WW1-17-A2-000'],
        'NAME': ['...KARTONOWE', '...KARTONOWE', '...KARTONOWE'],
        # ...
    }
    input_df = pd.DataFrame(input_data)

    # When
    result_df = converter.convert_layout_operations_to_main(input_df)

    # Then
    base_center_cm = result_df[result_df['SP_NR'] == 'WW1-17-A0-000']['CENTER_CM'].iloc[0]
    a1_center_cm = result_df[result_df['SP_NR'] == 'WW1-17-A1-000']['CENTER_CM'].iloc[0]
    a2_center_cm = result_df[result_df['SP_NR'] == 'WW1-17-A2-000']['CENTER_CM'].iloc[0]

    assert base_center_cm == a1_center_cm
    assert base_center_cm == a2_center_cm
```

---

## 6. Critical Tests (P0) Summary

The following tests **MUST** be implemented and passing before any refactoring work can begin.

-   `test_initialization_success`
-   `test_is_location_blocked` (for exact and cross-level matches)
-   `test_parse_location_id` (for standard format)
-   `test_convert_layout_operations_to_main_characterization` (Golden File test)
-   `test_cardboard_pairing`
-   `test_assignment_skips_blocked_layout_main`
-   A test to validate the final `ValueError` is raised if a blocked location is assigned.

```