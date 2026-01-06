# LocationConverter Edge Cases and Test Scenarios

This document outlines the critical edge cases, business rules, and error conditions that must be tested for the `LocationConverter` class in `src/liewood_wave_optimizer/data/converters.py` before any refactoring is attempted.

## `__init__` (Constructor)

| Function | Scenario | Input Example | Expected Output | Why Critical |
|---|---|---|---|---|
| `__init__` | All config files present | Standard instantiation | Converter object is created successfully, logs show configs loaded. | **Happy Path**: Ensures basic setup works. |
| `__init__` | `sp_class_config.yaml` missing | `sp_class_config_path` points to a non-existent file. | Converter is created, `sp_class_widths` is empty, a warning is logged. | **Graceful Failure**: The system should not crash if a config file is missing, but should operate in a safe, degraded mode. |
| `__init__` | `location_exceptions.yaml` missing | `exceptions_config_path` points to a non-existent file. | Converter is created, `blocked_locations` is empty, a warning is logged. | **Safety**: Ensures that a missing exceptions file doesn't prevent startup, but no locations will be considered blocked. |
| `__init__` | `layout_main_reference.csv` missing | `layout_main_reference_path` points to a non-existent file. | Converter is created, `layout_main_reference` is an empty DataFrame, a warning is logged. | **Core Functionality**: The main conversion will fail without this reference data; the system must handle its absence gracefully. |
| `__init__` | Corrupted YAML file | A config file contains invalid YAML syntax. | Converter creation fails with a `yaml.YAMLError` or logs an error and continues with empty config. | **Robustness**: The system must be resilient to malformed configuration files. |

## `is_location_blocked`

| Function | Scenario | Input Example | Expected Output | Why Critical |
|---|---|---|---|---|
| `is_location_blocked` | Exact blocked match | `"WW1-03-A-042"` (if in `location_exceptions.yaml`) | `(True, "hydrant")` | **Safety**: Core logic for preventing assignment to blocked locations like hydrants. |
| `is_location_blocked` | Cross-level blocking | `"WW1-03-A0-042"` (when `WW1-03-A-042` is blocked) | `(True, "hydrant")` | **Safety**: Ensures that blocking one level blocks the entire vertical stack at that place. |
| `is_location_blocked` | Not blocked | `"WW1-04-A-010"` | `(False, None)` | **Happy Path**: Correctly identifies a valid, non-blocked location. |
| `is_location_blocked` | Invalid location format | `"INVALID-LOCATION-STRING"` | `(False, None)` | **Robustness**: Should not crash on malformed input. |

## `parse_location_id`

| Function | Scenario | Input Example | Expected Output | Why Critical |
|---|---|---|---|---|
| `parse_location_id` | Standard format | `"WW1-12-A-068"` | `{'warehouse': 'WW1', 'row': '12', ...}` | **Happy Path**: Handles the most common location format. |
| `parse_location_id` | Format with DB prefix | `"-77166-WW1-17-A0-271"` | `{'warehouse': 'WW1', 'row': '17', ...}` | **Data Compatibility**: Ensures the system can handle real-world data coming from the database. |
| `parse_location_id` | Invalid format | `"WW1-12-068"` | `{}` | **Robustness**: Must gracefully handle unexpected formats without crashing. |

## `_is_pairable_location`

| Function | Scenario | Input Example | Expected Output | Why Critical |
|---|---|---|---|---|
| `_is_pairable_location` | Pairable type (Cardboard) | `sp_nr="WW1-17-A0-000"`, `sp_class="...KARTONOWE"` | `True` | **Business Rule**: Correctly identifies locations that must be paired, which is fundamental to the layout algorithm. |
| `_is_pairable_location` | Pairable type (Half-Pallet) | `sp_nr="WW1-05-A0-040"`, `sp_class="...POLOWKOWE"` | `True` | **Business Rule**: Ensures half-pallets are also paired correctly as per the updated logic. |
| `_is_pairable_location` | Non-pairable type (Pallet) | `sp_nr="WW1-17-A-003"`, `sp_class="...PALETY"` | `False` | **Business Rule**: Correctly identifies single-place locations. |
| `_is_pairable_location` | Pairable type on wrong level | `sp_nr="WW1-17-A-000"`, `sp_class="...KARTONOWE"` | `False` | **Business Rule**: Pairing logic should only apply to stackable levels like `A0`, not floor level `A`. |

## `convert_layout_operations_to_main`

This is the most complex function with the highest risk.

| Function | Scenario | Input Example | Expected Output | Why Critical |
|---|---|---|---|---|
| `convert_layout_...` | **Data Filtering**: High-rack levels | DataFrame contains locations with `LEVEL` 'B', 'C'. | These rows are filtered out and not included in the final output. | **Correctness**: Ensures only picker-accessible locations are processed. |
| `convert_layout_...` | **Data Filtering**: Wrong warehouse | DataFrame contains `SP_NR` from 'FQ1'. | These rows are filtered out. | **Correctness**: Ensures only data for the target warehouse is processed. |
| `convert_layout_...` | **Pairing**: Perfect pair | Rows for `...A0-000` and `...A0-001` exist. | Both rows get the same `PAIR_ID`, `CENTER_CM`, and `LAYOUT_MAIN`. | **Core Logic**: Validates the fundamental pairing mechanism. |
| `convert_layout_...` | **Pairing**: Orphaned pair member | Row for `...A0-001` exists, but `...A0-000` does not. | The single location still reserves the full 80cm width of a pair. | **Physical Constraint**: Reflects the real-world constraint that you can't use the other half of the pallet base. |
| `convert_layout_...` | **Module Overflow**: Locations exceed module capacity | A sequence of locations whose cumulative width > 260cm. | A new module is started, `MODULE_NR` increments, and `CUMULATIVE_WIDTH_CM` resets. | **Layout Accuracy**: Prevents placing more items in a physical module than it can hold. |
| `convert_layout_...` | **Vertical Stacking**: `A1` inherits from `A0` | Rows for `...A0-000` and `...A1-000` exist. | `A1-000` should have the same `CENTER_CM` and `LAYOUT_MAIN` as `A0-000`. | **Layout Accuracy**: Ensures vertical stacks are correctly aligned horizontally. |
| `convert_layout_...` | **Vertical Stacking**: Orphaned `A1` | Row for `...A1-000` exists, but no `...A0-000` base. | The `A1` location is marked as 'ORPHAN' and is not assigned a position. | **Data Quality**: Identifies data inconsistencies where stacked items lack a ground-level base. |
| `convert_layout_...` | **Mapping**: Closest `layout_main` is blocked | A location's `CENTER_CM` is closest to a blocked `layout_main` location. | The algorithm must skip the blocked location and assign the next closest *unblocked* `layout_main`. | **CRITICAL SAFETY**: Guarantees that no goods are ever assigned to unsafe or obstructed locations. |
| `convert_layout_...` | **Row Boundaries**: Row 3 vs Row 4 | Processing locations in Row 3 and Row 4. | The algorithm should use a max place of 85 for Row 3 and 82 for Row 4, as per `warehouse_setup.yaml`. | **Correctness**: The physical layout of the warehouse differs by row; the algorithm must respect this. |
| `convert_layout_...` | **Final Validation**: Assignment to blocked location | The final converted data has a `LAYOUT_MAIN` ID that is in `location_exceptions.yaml`. | The function must raise a `ValueError` and stop execution. | **CRITICAL SAFETY**: This is the final safety net to prevent a catastrophic data quality issue before the data is used for optimization. |
| `convert_layout_...` | **Input Data**: Empty DataFrame | An empty pandas DataFrame is passed in. | The function returns an empty DataFrame without errors. | **Robustness**: The function should handle empty inputs gracefully. |
| `convert_layout_...` | **Input Data**: Missing columns | DataFrame is missing the 'NAME' or 'CARDINAL_NR' column. | The function returns the DataFrame with empty coordinate columns and logs an error. | **Robustness**: Should not crash on incomplete data. |
