# Vertical Levels Analysis

**Date:** 2025-10-16
**Status:** ✅ RESOLVED

This document outlines the problem and the final implemented solution regarding the handling of vertical cardboard levels (A1-A4) in the layout conversion algorithm.

---

## 1. The Problem: Incorrect Horizontal Positioning

The initial algorithm treated vertical levels A1-A4 as if they took up horizontal space, similar to ground-level locations. This was physically incorrect and caused locations that should be in a single vertical stack to be spread across multiple modules.

### Physical Reality

All locations with the same `PLACE_NR` (e.g., `WW1-11-A0-000`, `WW1-11-A1-000`, `WW1-11-A2-000`, etc.) form a single vertical column at one horizontal position. The original algorithm failed to model this, incrementing the horizontal `current_position` for each vertical level, leading to module overflows and an incorrect layout.

```
        COLUMN 1 (place_nr=000)
        ┌──────────┐
        │ A4-000   │ ← 4th level
        ├──────────┤
        │ A3-000   │ ← 3rd level
        ├──────────┤
        │ A2-000   │ ← 2nd level
        ├──────────┤
        │ A1-000   │ ← 1st level
        ├──────────┼
        │ A0-000   │ ← Ground level
        └──────────┘
```

### Root Cause

The root cause was in `liewood_wave_optimizer/data/converters.py` within the `convert_layout_operations_to_main()` method. The logic iterated through all locations and added their width to a cumulative total, failing to group them by their shared horizontal `PLACE_NR`.

---

## 2. The Solution: Two-Phase Vertical Inheritance

The chosen and implemented solution was **Option B** from the initial analysis. This approach keeps all A1-A4 locations in the final `layout_main` file but correctly assigns their positions by having them inherit from their corresponding A0 ground-level base.

This was a critical requirement, as picking orders can contain locations from any vertical level (e.g., A3), and they must be present in the layout for route planning.

### Implementation Details

The algorithm in `converters.py` was refactored into a two-phase process:

**Phase 1: Ground Level Processing**
1.  The locations for a given row are split into two groups:
    *   `ground_locations`: Pallets (`A`) and cardboard ground levels (`A0`).
    *   `vertical_locations`: Cardboard vertical stacks (`A1`-`A4`).
2.  The algorithm first processes **only the `ground_locations`**. It calculates their module numbers, start/end positions, and center points (`CENTER_CM`) based on their physical width (e.g., 80cm for an A0 pair or an A pallet).
3.  A mapping is created: `place_nr_to_a0_assignment`.

**Phase 2: Vertical Inheritance**
1.  The algorithm then iterates through the `vertical_locations` (`A1`-`A4`).
2.  For each vertical location, it looks up its `PLACE_NR` in the `place_nr_to_a0_assignment` map created in Phase 1.
3.  It then **inherits all positional properties** (module number, start/end cm, and `CENTER_CM`) from its A0 base.
4.  Crucially, these vertical locations do not contribute to the cumulative width of the module, as their horizontal footprint is already accounted for by their A0 base.

### Validation and Result

This solution was tested on production data (Row 11) and validated:
-   **Correctness:** All 366 locations in the test row were processed, and all vertical levels (A1-A4) for a given `PLACE_NR` were correctly assigned the **same `MODULE_NR` and `CENTER_CM`** as their A0 base.
-   **No Overflows:** Module capacity is calculated correctly based only on ground-level items, preventing incorrect module overflow errors.
-   **Complete Data:** The final `layout_main` contains all locations, satisfying the requirement that picking locations from any level are available for route optimization.
