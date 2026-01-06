# BUG: Distance Matrix - Same Aisle Different Rows Returns 0

## Discovery Date
2025-11-10 22:30

## Severity
🔴 **CRITICAL** - Corrupts entire distance matrix, makes optimization algorithms unusable

## Status
🔴 **ACTIVE** - Matrix was built with bug on 2025-11-10 22:18

## Summary

The `calculate_warehouse_distance()` function in `app/admin_ui.py` has a critical bug where locations in the same physical aisle but different rows return distance = 0 instead of the actual walking distance.

## Impact

- **82 zero-distance pairs** for WW1-03-A-028 alone
- **~133,330 total zero values** in 1624x1624 matrix (should be only 1624 diagonal values)
- **Reports show nonsense**: Closest pairs all = 0 cm, farthest pairs show local distances instead of cross-warehouse
- **Optimization algorithms will fail**: TSP/VRP cannot work with incorrect distance matrix

## Root Cause

In `app/admin_ui.py` lines **2005-2009**:

```python
# Case 2: Same physical aisle (e.g., row 3 & 4), different rows
loc1_aisle = (loc1_row + 1) // 2
loc2_aisle = (loc2_row + 1) // 2
if loc1_aisle == loc2_aisle:
    # If they are in the same physical aisle, the distance is just along the aisle's axis
    return abs(loc1_center_cm - loc2_center_cm)  # ❌ BUG HERE!
```

**Problem**:
- Rows 3 and 4 are in the same physical aisle (aisle_2)
- They are on **opposite sides** of the corridor
- Current code only returns X-axis difference
- **Missing**: Aisle crossing distance (~335 cm width)

## Example Failure

### Location Pair
- `WW1-03-A-028`: Row 3, X=2570, Y=2000, Aisle=2
- `WW1-04-A-029`: Row 4, X=2570, Y=2000, Aisle=2

### Current Calculation
```python
if loc1_aisle == loc2_aisle:  # Both aisle_2
    return abs(2570 - 2570)   # Returns 0
```

### Expected Calculation
Picker must:
1. Walk along row 3 to exit point (0 cm if same X)
2. Cross the aisle width (335 cm)
3. Walk along row 4 to target (0 cm if same X)

**Total**: 335 cm, NOT 0 cm

### Verified in Matrix
```python
matrix[WW1-03-A-028, WW1-04-A-029] = 0.0 cm  # ❌ WRONG
# Should be: ~335 cm
```

## Affected Locations

All location pairs where:
- `(loc1_row + 1) // 2 == (loc2_row + 1) // 2` (same aisle)
- `loc1_row != loc2_row` (different rows)

Examples:
- Row 3 ↔ Row 4 (aisle_2): **~81 locations each = 81×81 = 6,561 pairs**
- Row 5 ↔ Row 6 (aisle_3): Similar count
- Row 7 ↔ Row 8 (aisle_4): Similar count
- ... and so on for all 10 aisles

**Total affected**: ~100,000+ pairs out of 2.6M total

## Evidence

### Matrix Statistics
```
Matrix shape: (1624, 1624)
Min value: 0.0
Max value: 20158.0
Zero values count: 133,330  # Should be only 1,624 (diagonal)
```

### Failed Report Outputs

**Top 10 Closest Pairs** (all zeros):
```
WW1-03-A-028 <-> WW1-04-A-052 : 0.0 cm
WW1-03-A-028 <-> WW1-04-A-060 : 0.0 cm
WW1-03-A-028 <-> WW1-04-A-059 : 0.0 cm
...
```

**Top 10 Farthest Pairs** (shows local distances, not cross-warehouse):
```
WW1-22-A-082 <-> WW1-22-A-082 : 0.0 cm  # Self pair!
WW1-22-A-082 <-> WW1-22-A-081 : 80.0 cm  # Same row, local
...
WW1-22-A-082 <-> WW1-22-A-038 : 4080.0 cm  # Max only 40m?
```

Should show:
```
WW1-03-A-002 <-> WW1-22-A-082 : ~20000 cm (200m)
```

## Correct Algorithm

### Same Aisle, Different Rows

When `loc1_aisle == loc2_aisle` but `loc1_row != loc2_row`:

```python
if loc1_aisle == loc2_aisle:
    if loc1_row == loc2_row:
        # True same row
        return abs(loc1_center_cm - loc2_center_cm)
    else:
        # Same aisle, opposite sides of corridor
        # Picker must cross the aisle
        aisle_width_cm = wh_config["warehouse_params"]["aisle_width_m"] * 100

        # Option 1: Walk to same X, then cross
        distance_along_row = abs(loc1_center_cm - loc2_center_cm)
        total_distance = distance_along_row + aisle_width_cm

        return total_distance
```

### Alternative (More Realistic)

Picker can exit at front OR rear, cross corridor, enter other row:

```python
if loc1_aisle == loc2_aisle and loc1_row != loc2_row:
    aisle_width_cm = wh_config["warehouse_params"]["aisle_width_m"] * 100

    # Path via front (002 side)
    min_x = layout_df["CENTER_CM"].min()
    dist_to_front_1 = abs(loc1_center_cm - min_x)
    dist_from_front_2 = abs(loc2_center_cm - min_x)
    path_front = dist_to_front_1 + aisle_width_cm + dist_from_front_2

    # Path via rear (082 side)
    max_x = layout_df["CENTER_CM"].max()
    dist_to_rear_1 = abs(max_x - loc1_center_cm)
    dist_from_rear_2 = abs(max_x - loc2_center_cm)
    path_rear = dist_to_rear_1 + aisle_width_cm + dist_from_rear_2

    return min(path_front, path_rear)
```

## Fix Location

**File**: `app/admin_ui.py`
**Function**: `calculate_warehouse_distance()`
**Lines**: 2005-2009

### Current Code
```python
# Case 2: Same physical aisle (e.g., row 3 & 4), different rows
loc1_aisle = (loc1_row + 1) // 2
loc2_aisle = (loc2_row + 1) // 2
if loc1_aisle == loc2_aisle:
    # If they are in the same physical aisle, the distance is just along the aisle's axis
    return abs(loc1_center_cm - loc2_center_cm)
```

### Fixed Code
```python
# Case 2: Same physical aisle (e.g., row 3 & 4), different rows
loc1_aisle = (loc1_row + 1) // 2
loc2_aisle = (loc2_row + 1) // 2
if loc1_aisle == loc2_aisle:
    if loc1_row == loc2_row:
        # Truly same row - just X difference
        return abs(loc1_center_cm - loc2_center_cm)
    else:
        # Same aisle but opposite sides - must cross corridor
        aisle_width_cm = wh_config["warehouse_params"]["aisle_width_m"] * 100

        # Calculate both paths (front and rear) and choose minimum
        min_x = layout_df["CENTER_CM"].min()
        max_x = layout_df["CENTER_CM"].max()

        # Path via front
        dist_to_front_1 = abs(loc1_center_cm - min_x)
        dist_from_front_2 = abs(loc2_center_cm - min_x)
        path_front = dist_to_front_1 + aisle_width_cm + dist_from_front_2

        # Path via rear
        dist_to_rear_1 = abs(max_x - loc1_center_cm)
        dist_from_rear_2 = abs(max_x - loc2_center_cm)
        path_rear = dist_to_rear_1 + aisle_width_cm + dist_from_rear_2

        return min(path_front, path_rear)
```

## Testing Strategy

### Unit Tests Required

1. **Same row, same X**: Should return 0
2. **Same row, different X**: Should return X difference
3. **Same aisle, different rows, same X**: Should return aisle_width (335 cm)
4. **Same aisle, different rows, different X**: Should account for both X and crossing
5. **Different aisles**: Existing logic should work (already tests front/rear paths)

### Test Cases

```python
def test_same_aisle_different_rows():
    # Row 3 and 4 at same X position
    dist = calculate_warehouse_distance("WW1-03-A-028", "WW1-04-A-029", ...)
    assert dist == 335.0, f"Expected 335 cm, got {dist}"

    # Row 3 and 4 at different X positions
    dist = calculate_warehouse_distance("WW1-03-A-002", "WW1-04-A-082", ...)
    expected = min(
        abs(50 - 50) + 335,  # Front path
        abs(7490 - 50) + abs(7490 - 7490) + 335  # Rear path
    )
    assert abs(dist - expected) < 1, f"Expected {expected} cm, got {dist}"
```

### Validation After Fix

1. Rebuild distance matrix
2. Check statistics:
   ```python
   assert (matrix == 0).sum() == 1624  # Only diagonal
   assert matrix.min() > 0  # Excluding diagonal
   assert matrix.max() > 15000  # Cross-warehouse should be ~200m
   ```
3. Check reports:
   - Closest pairs should be ~80 cm (adjacent in same row)
   - Farthest pairs should be ~200 m (WW1-03 to WW1-22 opposite ends)

## Next Steps

1. **Gemini**: Fix algorithm in `admin_ui.py:2005-2009`
2. **Add unit tests** for same-aisle-different-rows cases
3. **Rebuild matrix**: Delete old files, rebuild with fixed code
4. **Validate reports**: Check closest/farthest pairs make sense
5. **Update documentation**: Add section on aisle crossing logic

## References

- Matrix file: `data/processed/distance_matrix.npy`
- Metadata: `data/processed/distance_matrix_meta.json`
- Config: `config/warehouse_setup.yaml`
- Layout: `src/liewood_wave_optimizer/resources/layout_main_reference.csv`

## Historical Context

- **Built**: 2025-11-10 22:18 (46 minutes build time)
- **Discovered**: 2025-11-10 22:30 (during report analysis)
- **User report**: "pokazuje jakies bez sensu porównanie"
- **Root cause identified**: Same-aisle logic missing corridor crossing

---

**Priority**: Fix immediately before any optimization work. Current matrix is unusable for routing algorithms.
