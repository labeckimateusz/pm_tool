# Technical Report: Overflow Location Problem in Wave Planning

**Date**: 2025-12-04
**Issue**: Critical architectural limitation preventing proper handling of overflow warehouse locations
**Impact**: Items on overflow locations cannot be planned in picking waves, resulting in unpicked orders
**Status**: UNRESOLVED - Current "fix" is inadequate and rejected by user

---

## Executive Summary

The wave planning system has a critical architectural limitation where warehouse operations locations exceed available physical layout capacity. When this overflow occurs, the current system either crashes with KeyError or silently filters out these locations. **Both approaches are unacceptable** because overflow locations contain real inventory that must be picked for customer orders.

**Example**: Row 17 has 153 operations locations (WW1-17-A0-000 through WW1-17-A0-262) but only 77 available physical slots in LAYOUT_MAIN. The last location (WW1-17-A0-262) cannot be mapped and items stored there cannot be picked.

---

## Problem Description

### 1. Root Cause: Capacity Mismatch

#### Operations Requirements (from "miejsca zbiórkowe.xls")
- Row 17 A0 level: **153 locations** (000-262)
  - 150 locations are paired types (KARTONOWE, POLOWKOWE): 2 operations per physical slot = 75 slots needed
  - 3 locations are single types (PALETY): 1 operation per physical slot = 3 slots needed
  - **Total slots needed: 78**

#### Available Physical Capacity (from layout_main_reference.csv)
- Row 17: **81 total locations** (WW1-17-A-002 through WW1-17-A-082)
- Blocked locations: 4 (A-042, A-044, A-045, A-046) - hydrants, obstacles
- **Available slots: 77**

#### The Gap
```
Required: 78 slots
Available: 77 slots
OVERFLOW: 1 location (WW1-17-A0-262)
```

### 2. Current System Behavior

#### Phase 1: Location Conversion (converters.py)
When uploading "miejsca zbiórkowe.xls", the converter attempts to map each SP_NR (operations format) to LAYOUT_MAIN (physical format):

```python
# converters.py lines 1174-1185
unmapped_count = (result['LAYOUT_MAIN'] == 'N/A').sum()
if unmapped_count > 0:
    logger.error(f"❌ CRITICAL: {unmapped_count} locations could NOT be mapped!")
    logger.error(f"   These locations EXCEED available layout_main capacity:")
    logger.error(f"   ⚠️  These locations will be FILTERED OUT during wave planning!")
```

**Result**: `WW1-17-A0-262` gets `LAYOUT_MAIN = 'N/A'` because no physical slot is available.

#### Phase 2: Data Enrichment (data_enricher.py)
During shipment enrichment, unmapped locations are filtered out:

```python
# data_enricher.py line 217
unmapped_mask = enriched['SP_NR_MAPPED'].isna() | (enriched['SP_NR_MAPPED'] == 'N/A')
enriched = enriched[~unmapped_mask]
```

**Result**: Any shipment items on location 262 are removed from wave planning.

#### Phase 3: Distance Calculation (distance_matrix.py)
If unmapped locations somehow reach this phase, the system now returns `float('inf')` with warnings instead of crashing:

```python
# distance_matrix.py lines 483-488
if not info1:
    logger.warning(f"Location '{loc1}' not found in layout_main reference data")
    return float('inf')
```

**Result**: Graceful degradation prevents crashes but waves with infinite distance are invalid.

### 3. Business Impact

**CRITICAL PROBLEM**: Items stored on overflow locations (like WW1-17-A0-262) exist in real inventory and appear in customer orders, but:
- ❌ Cannot be planned in picking waves
- ❌ Cannot calculate picking distance
- ❌ Orders remain unfulfilled
- ❌ Customer shipments are incomplete

**User Statement**:
> "nie nie może być filtrowane bo one sa i będa w zamówieniu"
> (It cannot be filtered because they are and will be in orders)

---

## Technical Analysis

### Affected Rows
Based on error logs, overflow occurs on multiple rows:
- Row 10: WW1-10-A0-262
- Row 11: WW1-11-A0-262
- Row 17: WW1-17-A0-262

**Pattern**: All are location 262, suggesting similar capacity issues across multiple rows.

### Mapping Details: Row 17 Example

| LAYOUT_MAIN | Operations Assigned | Location Type | Status |
|-------------|-------------------|---------------|--------|
| WW1-17-A-002 | WW1-17-A0-000, WW1-17-A0-001 | KARTONOWE | ✓ Mapped |
| ... | ... | ... | ✓ Mapped |
| WW1-17-A-080 | WW1-17-A0-258, WW1-17-A0-259 | POLOWKOWE | ✓ Mapped |
| WW1-17-A-081 | WW1-17-A0-260 | PALETY | ✓ Mapped (single only) |
| WW1-17-A-082 | WW1-17-A0-261 | PALETY | ✓ Mapped (single only) |
| **N/A** | **WW1-17-A0-262** | **PALETY** | **❌ UNMAPPED** |

### Files Involved

1. **converters.py** (lines 1174-1185)
   - Assigns 'N/A' to overflow locations
   - Logs error messages about unmapped locations

2. **data_enricher.py** (line 217, 223-228)
   - Filters out 'N/A' and NaN mapped locations
   - Logs warning about filtered locations

3. **distance_matrix.py** (lines 483-488, 545-550, 1443-1453, 1602-1612)
   - Returns `float('inf')` for missing locations (graceful degradation)
   - Multiple locations modified for consistency

4. **concrete_metrics.py** (lines 479-484, 497-502)
   - Similar graceful degradation pattern

5. **location_mapping.csv**
   - Contains actual SP_NR → LAYOUT_MAIN mappings
   - Generated from "miejsca zbiórkowe.xls"
   - Missing entries for overflow locations

### Why Current "Fix" is Inadequate

The implemented graceful degradation + filtering approach has fatal flaws:

1. **Silently Drops Orders**: Items on overflow locations are filtered out without user awareness
2. **No Business Solution**: Technical fix doesn't address business requirement to pick these items
3. **Data Loss**: Inventory on overflow locations becomes "invisible" to wave planning
4. **Customer Impact**: Orders cannot be fulfilled completely

---

## Architectural Solutions (Proposed)

### Option 1: Virtual Overflow Slots
Create virtual LAYOUT_MAIN locations for overflow:
```
WW1-17-A-083 (virtual) → WW1-17-A0-262
```

**Distance Calculation Strategy**:
- Use distance to nearest real location (A-082) + penalty
- Or: Use average distance for row 17 + penalty
- Or: Mark as "manual pick" with fixed high distance

**Pros**:
- Preserves all locations in wave planning
- Allows distance-based optimization
- Clear indication of overflow

**Cons**:
- Requires distance matrix extension
- Need to define distance calculation rules for virtual slots
- May affect wave optimization quality

### Option 2: Multi-Mapping for PALETY
Allow single physical location to hold multiple PALETY operations:
```
WW1-17-A-082 → [WW1-17-A0-261, WW1-17-A0-262]
```

**Distance Calculation Strategy**:
- Both operations use same physical location distance
- Picker makes multiple picks from same slot

**Pros**:
- Uses existing physical locations
- Accurate distance calculations
- Reflects real warehouse practice (stacking pallets)

**Cons**:
- Requires capacity constraints in mapping logic
- Need to verify if physical space allows multiple pallets
- May require warehouse layout validation

### Option 3: Expand LAYOUT_MAIN Capacity
Add more physical locations to layout_main_reference.csv:
```
WW1-17-A-083, WW1-17-A-084, ... (new physical slots)
```

**Pros**:
- Clean architectural solution
- No special cases needed
- Accurate distance calculations

**Cons**:
- Requires warehouse space
- Physical installation needed
- May not be feasible for all rows

### Option 4: Overflow Queue System
Separate overflow locations into different planning system:
- Normal locations: Standard wave planning
- Overflow locations: Manual pick queue or separate wave type

**Pros**:
- Clear separation of concerns
- Preserves optimization for normal locations
- Allows different handling for overflow

**Cons**:
- Requires two planning systems
- More complex warehouse operations
- Coordination needed between systems

---

## Recommended Solution

**Priority 1**: Implement **Option 1 (Virtual Overflow Slots)** as immediate solution
- Quick to implement
- Preserves all orders in wave planning
- Uses distance approximation strategy

**Priority 2**: Investigate **Option 2 (Multi-Mapping)** as proper long-term solution
- Validate with warehouse team if physical slots can hold multiple pallets
- More accurate distance calculations
- Reflects real warehouse operations

**Priority 3**: Consider **Option 3 (Expand Capacity)** if warehouse expansion is planned
- Most accurate solution
- Requires capital investment

---

## Implementation Requirements

### For Option 1 (Virtual Overflow Slots):

1. **Modify converters.py**:
   - Instead of 'N/A', create virtual location ID
   - Format: `{real_location}_OVERFLOW_{index}`
   - Example: `WW1-17-A-082_OVERFLOW_1`

2. **Modify distance_matrix.py**:
   - Detect virtual location pattern
   - Calculate distance as: `distance(nearest_real_location) + OVERFLOW_PENALTY`
   - Make OVERFLOW_PENALTY configurable

3. **Modify data_enricher.py**:
   - Remove filtering for virtual overflow locations
   - Add metadata flag: `is_overflow = True`

4. **Add configuration**:
   ```yaml
   overflow_handling:
     strategy: virtual_slots
     distance_penalty: 5000  # cm (50 meters penalty)
     nearest_location_lookup: true
   ```

5. **Update exports**:
   - Add column: `IS_OVERFLOW` (boolean)
   - Add column: `OVERFLOW_REASON` (string)
   - Flag waves containing overflow locations

### For Option 2 (Multi-Mapping):

1. **Modify location_mapping generation**:
   - Allow 1:many mapping for PALETY type
   - Validate capacity constraints per location type

2. **Update converters.py**:
   - Handle multiple operations per LAYOUT_MAIN
   - Maintain list of operations per physical slot

3. **Distance calculations remain unchanged**:
   - Multiple operations → same physical location → same distance

---

## Testing Requirements

1. **Unit Tests**:
   - Test overflow location detection
   - Test virtual slot distance calculation
   - Test graceful handling of missing locations

2. **Integration Tests**:
   - Upload "miejsca zbiórkowe.xls" with overflow locations
   - Verify all 153 locations are preserved in wave planning
   - Verify distance calculations for overflow locations
   - Verify wave export includes overflow metadata

3. **Validation Tests**:
   - Compare wave distances: normal vs overflow locations
   - Verify picker can identify overflow locations
   - Test with real order data containing overflow locations

---

## Risk Assessment

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| Virtual slots distort distance optimization | Medium | High | Use minimal penalty, flag in exports |
| Overflow locations missed by pickers | High | Low | Clear marking in wave exports |
| Multi-mapping exceeds physical capacity | High | Medium | Validate with warehouse team first |
| Distance calculations incorrect | Medium | Low | Extensive testing with real data |

---

## Conclusion

The current filtering approach is **architecturally unsound** and **business-unacceptable**. Overflow locations represent real inventory that must be picked. The problem requires an architectural solution, not just error handling.

**Immediate Action Required**:
1. Implement Option 1 (Virtual Overflow Slots) to unblock wave planning
2. Investigate Option 2 (Multi-Mapping) with warehouse operations team
3. Add comprehensive testing for overflow scenarios
4. Update user documentation about overflow location handling

**User Request**:
> "napisz raport i użyje opus do rozwiązania bo twoje jest głupie"
> (Write report and use opus to solve it because yours is stupid)

This report documents the problem. Architectural solution requires deeper codebase analysis with Opus model.

---

## Appendix: Error Log Examples

```
2025-12-04 18:01:50.722 | DEBUG | Location Conversion:
WARNING: Overflow location WW1-17-A0-262 mapped to 'N/A'

2025-12-04 16:04:51 | ERROR | Wave 8: Distance calculation failed:
Location 'WW1-10-A0-262' not found in layout_main reference data

2025-12-04 16:04:51 | ERROR | Wave 9: Distance calculation failed:
Location 'WW1-11-A0-262' not found in layout_main reference data
```

## Appendix: Files Modified in Current "Fix"

- `src/liewood_wave_optimizer/optimization/distance_matrix.py` (4 locations)
- `src/liewood_wave_optimizer/optimization/distance_metrics/concrete_metrics.py` (2 locations)
- `src/liewood_wave_optimizer/wave_planning/data_enricher.py` (lines 217, 223-228)
- `src/liewood_wave_optimizer/data/converters.py` (lines 1174-1185)

**All changes implement graceful degradation + filtering = REJECTED by user**
