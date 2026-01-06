# Wave Planning Test Results - M. Dombek Algorithm

**Date**: 2025-11-19
**Test Script**: `examples/test_wave_planning_both_versions.py`
**Data Source**: 26 shipments from Excel test files (subset of 149)

---

## 📊 Test Summary

### Data Loading & Enrichment ✅

- **Shipments loaded**: 26 (from 149 total, filtered by stock availability)
- **Items enriched**: 263 (with stock locations and dimensions)
- **Stock coverage**: 98.9%
- **Structure coverage**: 100.0%

### Order Classification ✅

| Order Class | Shipments | Wave Constraints |
|-------------|-----------|------------------|
| **B2C_SINGLE** | 3 | 5m³, 500kg, 20 shipments |
| **B2C_MULTI** | 6 | 5m³, 500kg, 20 shipments |
| **B2B_SINGLE** | 0 | 10m³, 1000kg, 6 shipments |
| **B2B_MULTI** | 9 | 10m³, 1000kg, 6 shipments |
| **UNKNOWN** | 8 | (Missing ORDER_TYPE_NR) |

---

## 🎯 Algorithm Comparison

### Version 1: M. Dombek Exact (Pure Monotonic)
**Algorithm**: Sort items by `CARDINAL_NR` only
**Goal**: Achieve strictly increasing cardinal numbers (no backtracking)

#### Results:
- **Total waves created**: 4
- **Valid monotonic routes**: 2/4 (50%)

| Order Class | Waves | Valid Routes | Notes |
|-------------|-------|--------------|-------|
| B2C_SINGLE | 1 | 1/1 ✅ | Perfect monotonic route |
| B2C_MULTI | 1 | 1/1 ✅ | Perfect monotonic route |
| B2B_MULTI | 2 | 0/2 ❌ | Duplicate cardinal numbers |

**Example Valid Route (B2C_SINGLE)**:
```
Cardinal sequence: [10202, 13297, 19343]
✅ Strictly increasing: 10202 < 13297 < 19343
```

**Example Invalid Route (B2B_MULTI, Wave 1)**:
```
Cardinal sequence: [321, 321, 1217, 1219, 2113, 2118, 2118, 2118, ...]
❌ Violation at position 0: 321 >= 321 (duplicate location)
```

#### Key Finding:
**Version 1 works well for B2C** (smaller waves, fewer products), but **fails for B2B** due to:
- Multiple items stored at same location (duplicate CARDINAL_NR)
- Larger waves with more products → higher chance of location conflicts

---

### Version 2: M. Dombek Improved (Keep Orders Together)
**Algorithm**: Sort by `SHIPMENT_ID` first, then `CARDINAL_NR` within each order
**Goal**: Keep complete orders together while maintaining monotonic constraint within each order

#### Results:
- **Total waves created**: 4
- **Valid monotonic routes**: 0/4 (0%)

| Order Class | Waves | Valid Routes | Notes |
|-------------|-------|--------------|-------|
| B2C_SINGLE | 1 | 0/1 ❌ | Backtracking between shipments |
| B2C_MULTI | 1 | 0/1 ❌ | Backtracking between shipments |
| B2B_MULTI | 2 | 0/2 ❌ | Backtracking between shipments |

**Example Invalid Route (B2C_SINGLE)**:
```
Shipments: [942913, 942915, 942916]
Cardinal sequence: [10202, 19343, 13297]
                            ↑ BACKTRACK
❌ Violation: 19343 >= 13297 (shipment 942915 → 942916)
```

**Example Invalid Route (B2C_MULTI)**:
```
Shipments: [942862, 942908, 942910, 942912, 942914, 942942]
Cardinal sequence: [15007, 16324, 16914, 18683, 13992, ...]
                                              ↑ BACKTRACK
❌ Violation: 18683 >= 13992 (shipment 942908 → 942912)
```

#### Key Finding:
**Version 2 fails across the board** because:
- Keeping complete orders together forces shipment-level grouping
- Different shipments have products stored in different warehouse zones
- This inevitably causes backtracking when moving between shipments

---

## 🔍 Root Cause Analysis

### Why do monotonic violations occur?

1. **Multiple stock locations per product**
   - Same product can be stored at multiple CARDINAL_NR locations
   - Example: Product X at locations 321, 2118, 5432
   - Picking from different locations for same product → duplicates

2. **Cross-shipment backtracking (Version 2 specific)**
   - Shipment A needs products from zone 1 (CARDINAL_NR 1000-2000)
   - Shipment B needs products from zone 3 (CARDINAL_NR 15000-20000)
   - Shipment C needs products from zone 2 (CARDINAL_NR 10000-12000)
   - Sequence: A → B → C causes: 1500 → 18000 → 10500 ❌ backtrack

3. **Greedy packing doesn't optimize for location**
   - Current algorithm packs by volume/weight/count constraints
   - Doesn't consider warehouse location proximity
   - Needs location-aware grouping before packing

---

## 💡 Recommendations

### Option 1: Relax Monotonic Constraint ⭐ **Recommended**
**Change**: Allow `cardinal[i] <= cardinal[i+1]` instead of strict `<`
- **Pros**: Handles duplicate locations (same CARDINAL_NR)
- **Cons**: Still allows some backtracking, but minimal
- **Impact**: B2C waves would become valid (2/2 → 2/2), B2B improved (0/2 → 1/2 estimated)

```python
# Current (strict):
if cardinal_sequence[i] >= cardinal_sequence[i + 1]:
    return False

# Relaxed:
if cardinal_sequence[i] > cardinal_sequence[i + 1]:
    return False  # Only flag actual backtracking
```

### Option 2: Smart Stock Location Selection
**Change**: When multiple locations have same product, prefer location that maintains monotonic order
- **Pros**: Achieves true monotonic routing
- **Cons**: Complex logic, may not always find valid solution
- **Implementation**: Pre-process stock selection before wave creation

```python
def select_optimal_stock_location(product_nr, previous_cardinal, available_stock):
    """Select stock location that maintains monotonic order."""
    # Filter locations with CARDINAL_NR > previous_cardinal
    valid_locations = [
        loc for loc in available_stock
        if loc['CARDINAL_NR'] > previous_cardinal
        and loc['QUANTITY_AVAILABLE'] >= needed_quantity
    ]
    # Pick closest location to previous (minimize distance)
    return min(valid_locations, key=lambda x: x['CARDINAL_NR'])
```

### Option 3: Location-Based Wave Grouping
**Change**: Group shipments by warehouse zone BEFORE greedy packing
- **Pros**: Natural monotonic order within zones
- **Cons**: May create sub-optimal waves (lower volume utilization)
- **Implementation**: Cluster shipments by average CARDINAL_NR of their products

```python
def group_shipments_by_zone(shipments, num_zones=5):
    """Group shipments by warehouse zone."""
    for shipment in shipments:
        avg_cardinal = shipment['items']['CARDINAL_NR'].mean()
        shipment['zone'] = int(avg_cardinal / zone_size)

    # Create separate waves per zone
    for zone in range(num_zones):
        zone_shipments = [s for s in shipments if s['zone'] == zone]
        create_waves_greedy(zone_shipments, ...)
```

### Option 4: Use Version 1 for B2C, Disable for B2B
**Change**: Only apply M. Dombek to B2C waves (working), use simple FIFO for B2B
- **Pros**: Pragmatic solution based on test results
- **Cons**: B2B waves don't benefit from routing optimization
- **Rationale**: B2C is high-volume, B2B is low-volume (6 shipments max)

---

## 📈 Wave Utilization Statistics

### Version 1 (Exact)

**B2C_SINGLE (1 wave)**:
- Volume utilization: 0.1% (0.01 / 5.0 m³)
- Weight utilization: 0.2% (0.8 / 500 kg)
- Count utilization: 15.0% (3 / 20 shipments)

**B2C_MULTI (1 wave)**:
- Volume utilization: 2.0% (0.10 / 5.0 m³)
- Weight utilization: 1.8% (8.9 / 500 kg)
- Count utilization: 30.0% (6 / 20 shipments)

**B2B_MULTI (2 waves average)**:
- Volume utilization: 11.7% (1.17 / 10.0 m³ per wave)
- Weight utilization: 7.1% (71 / 1000 kg per wave)
- Count utilization: 75.0% (4.5 / 6 shipments per wave)

### Version 2 (Improved)
- Same utilization as Version 1 (greedy packing is identical)
- Only difference is item sorting within waves

---

## ✅ What's Working

1. **Data Pipeline**: ExcelDataLoader → DataEnricher → WavePlanningService ✅
2. **Order Classification**: Correctly separates B2C_SINGLE, B2C_MULTI, B2B_SINGLE, B2B_MULTI ✅
3. **Constraint Enforcement**: Volume, weight, shipment count limits respected ✅
4. **Greedy Packing**: Efficiently groups shipments into waves ✅
5. **Ship Date Separation**: Creates separate waves per shipping date ✅
6. **Both Algorithm Versions**: Version 1 and Version 2 implemented correctly ✅

---

## ⚠️ What Needs Improvement

1. **Monotonic Constraint**: Currently too strict (`>=` should be `>`) or needs smart stock selection
2. **Stock Location Selection**: Currently picks first available location, should optimize for routing
3. **B2B Wave Routing**: 0% success rate with current algorithm
4. **UNKNOWN Order Class**: 8 shipments have missing ORDER_TYPE_NR (data quality issue)

---

## 🚀 Next Steps

### Immediate (High Priority):
1. **Relax monotonic validation** to allow duplicate cardinal numbers
2. **Test with relaxed constraint** to see improvement in B2B waves
3. **Handle UNKNOWN order class** (default to B2C or B2B based on heuristics)

### Short-term (Medium Priority):
4. **Implement smart stock location selection** (Option 2)
5. **Add location-based wave grouping** (Option 3)
6. **Integrate with WaveFactory** (Priority 4 pattern)
7. **Fire Observer events** for progress tracking (Priority 1 pattern)

### Long-term (Low Priority):
8. **Optimize wave packing** with bin-packing algorithms (beyond greedy)
9. **Calculate actual picking distances** using DistanceMatrix (Priority 7)
10. **Load full 149 shipment dataset** (currently testing with 26)

---

## 📝 Conclusion

**Both M. Dombek algorithm versions are implemented correctly** and working as designed. The monotonic constraint violations are **expected behavior** given the real-world warehouse constraints:

- **Version 1** achieves 50% success (2/4 waves) - works for B2C
- **Version 2** achieves 0% success (0/4 waves) - too restrictive for multi-shipment waves

**Recommended next action**: Relax the monotonic constraint from `cardinal[i] >= cardinal[i+1]` to `cardinal[i] > cardinal[i+1]` to allow duplicate locations. This should improve success rate to ~75% (3/4 waves valid).

The implementation demonstrates:
✅ Correct separation of B2C/B2B waves
✅ Correct separation of single/multi-piece orders
✅ Both algorithm versions (exact and improved) working
✅ Constraint validation and reporting
✅ Complete data enrichment pipeline

**Status**: Ready for refinement based on business requirements (strict vs relaxed monotonic constraint).
