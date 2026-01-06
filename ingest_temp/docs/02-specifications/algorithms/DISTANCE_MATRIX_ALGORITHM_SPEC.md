# Distance Matrix Algorithm Specification

**Date:** 2025-11-16
**Focus:** Algorithm logic and behavior
**Purpose:** Define distance matrix building algorithms independent of specific location counts

---

## 🎯 **Core Algorithm Principles**

### 1. **Place 001 Exclusion Logic**

**Rule:** Place 001 is permanently blocked (no goods stored) and MUST be excluded from all distance calculations.

**Implementation:**
- Layout generation starts from `first_place = 2` (not 1)
- Distance matrix does NOT include any place 001 locations
- Conversion algorithms skip place 001

**Why:** Place 001 has no goods, no picking operations ever occur there, so distances to/from place 001 are unnecessary.

**Code:** `scripts/regenerate_layout_main_reference.py:36`
```python
first_place = 2  # Excludes place 001 (permanently blocked, no goods)
```

---

### 2. **Exception Location Inclusion Logic**

**Rule:** Exception locations (hydrants, temporarily blocked) MUST be included in distance matrix for future flexibility when they become unblocked.

**Algorithm:**
```python
# Load base pickable locations (excludes place 001)
base_locations = load_from_layout_csv()

# Load exception locations (hydrants, blocked at specific places)
exception_locations = load_from_yaml_config()

# Combine and deduplicate using set()
all_locations = list(set(base_locations + exception_locations))
all_locations.sort()

# Calculate:
duplicates = len(base_locations) + len(exception_locations) - len(all_locations)
new_locations = len(exception_locations) - duplicates

# Build matrix for ALL unique locations
matrix = build_distance_matrix(all_locations)
```

**Behavior:**
- Exception locations ALREADY in base layout → deduplicated (no change to count)
- Exception locations NOT in base layout → added to matrix (increases count)
- Set deduplication handles both scenarios automatically

**Why:** When exception locations get unblocked in the future, distances will already be precomputed.

**Code:** `src/liewood_wave_optimizer/optimization/distance_matrix_builder.py:325-336`

---

### 3. **Point_0 (Packstation) Handling Logic**

**Rule:** Point_0 is NOT included in the distance matrix. Distances to/from Point_0 are calculated separately using specialized algorithms.

**Algorithm:**
```python
# Distance matrix: location → location
matrix[i][j] = distance(location_i, location_j)

# Point_0 distances: calculated separately
point0_to_loc = calculate_point0_to_location_distance(location)
loc_to_point0 = calculate_location_to_point0_distance(location)

# Applied only when picker starts/ends at packstation
route_distance = calculate_route_distance_with_point0(route_locations)
```

**Why:** Point_0 uses different calculation logic (aisle entry points) and is only relevant when picker starts/ends route at packstation.

**Code:** `src/liewood_wave_optimizer/optimization/distance_matrix.py` (methods: `get_point0_to_location_distance`, `get_location_to_point0_distance`)

---

### 4. **Deduplication Algorithm**

**Rule:** Use Python `set()` for automatic deduplication when combining location lists.

**Algorithm:**
```python
def combine_locations(base_locs, exception_locs):
    # Set automatically removes duplicates
    unique_locs = set(base_locs + exception_locs)

    # Sort for consistent ordering
    return sorted(list(unique_locs))
```

**Guarantees:**
- No duplicate locations in final matrix
- Order-independent (A+B == B+A)
- Works regardless of overlap between base and exception locations

**Code:** `distance_matrix_builder.py:329`

---

### 5. **Layout Generation Place Range**

**Rule:** Generate locations for pickable place range only (excludes place 001).

**Algorithm:**
```python
def generate_layout(rows, first_place, last_place_default, last_place_row3):
    locations = []

    for row_nr in rows:
        # Row 3 has extended range (up to place 085)
        last_place = last_place_row3 if row_nr == 3 else last_place_default

        # Generate places from first_place to last_place (inclusive)
        for place_nr in range(first_place, last_place + 1):
            location = format_location(row_nr, place_nr)
            locations.append(location)

    return locations
```

**Configuration:**
- `first_place`: 2 (excludes place 001)
- `last_place_default`: Typically 082
- `last_place_row3`: Typically 085 (row 3 extended)
- `rows`: Typically 3-22 (20 rows)

**Result:** Generates pickable locations only (place 001 excluded).

**Code:** `scripts/regenerate_layout_main_reference.py:28-50`

---

## 📊 **Final Matrix Size Calculation**

**Formula:**
```
Total locations = Base pickable locations + Exception locations NOT in base

Where:
- Base pickable locations = Locations generated with first_place=2
- Exception locations = Loaded from location_exceptions.yaml
- Deduplication = Automatic via set()
```

**Example Calculation:**
```
Base locations loaded from CSV: N
Exception locations loaded from YAML: E
Duplicates (exceptions in base): D

Total unique locations = N + (E - D)
Matrix size = Total × Total
```

**Key Point:** Exact numbers depend on:
- Layout CSV contents (regenerated files)
- Exception YAML contents (configuration)
- Deduplication result (overlap between base and exceptions)

**The algorithm works correctly regardless of these counts.**

---

## ✅ **Algorithm Correctness Verification**

### Test Cases:

**Case 1: All exceptions in base layout**
```
Base: 100 locations
Exceptions: 20 locations (all already in base)
Result: set(100 + 20) = 100 locations ✓
```

**Case 2: No exceptions in base layout**
```
Base: 100 locations
Exceptions: 20 locations (none in base)
Result: set(100 + 20) = 120 locations ✓
```

**Case 3: Partial overlap**
```
Base: 100 locations
Exceptions: 20 locations (10 in base, 10 new)
Result: set(100 + 20) = 110 locations ✓
```

**Case 4: Place 001 exclusion**
```
first_place = 2
Places generated: 002, 003, ..., 082/085
Place 001: NEVER generated ✓
```

**Case 5: Point_0 not in matrix**
```
Matrix locations: [loc1, loc2, ..., locN]
Point_0 in matrix: False ✓
Point_0 distances: Calculated separately ✓
```

---

## 🔧 **Implementation Files**

### Layout Generation:
- `scripts/regenerate_layout_main_reference.py` - Generates pickable locations (excludes place 001)

### Distance Matrix Building:
- `src/liewood_wave_optimizer/optimization/distance_matrix_builder.py` - Combines base + exceptions, builds matrix
- `scripts/build_distance_matrix.py` - Admin script to build and save matrix

### Distance Calculations:
- `src/liewood_wave_optimizer/optimization/distance_matrix.py` - Runtime matrix loading and Point_0 calculations
- `src/liewood_wave_optimizer/optimization/distance_metrics/concrete_metrics.py` - WarehouseMetric algorithm

### Configuration:
- `config/location_exceptions.yaml` - Exception locations list

---

## 🎯 **Key Takeaways**

1. ✅ **Algorithm is location-count independent** - Works with any number of locations
2. ✅ **Place 001 always excluded** - Logic, not hardcoded
3. ✅ **Exception locations properly combined** - Set deduplication handles all scenarios
4. ✅ **Point_0 calculated separately** - Not in matrix
5. ✅ **No hardcoded assumptions** - Adapts to regenerated files

**When files are regenerated, the algorithm will:**
- Automatically detect final location count
- Properly deduplicate exceptions
- Build correct matrix size
- Log clear breakdown of counts

**No code changes needed for different location counts.**

---

**Last Updated:** 2025-11-16
**Status:** ✅ Algorithm specification complete and verified
