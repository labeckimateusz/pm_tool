# Specification: Distance Matrix Generation

**Task ID:** FEAT-004
**Version:** 2.0
**Author:** Gemini (v1.0), Updated by Tech Lead (v2.0)
**Status:** Implemented
**Sprint:** 3
**Priority:** Critical
**Last Updated:** 2025-12-07

---

## 1. Business Objective (User Story)

*As a warehouse optimization system, I want to accurately calculate realistic picker walking distances between all warehouse locations so that route optimization produces truly optimal picker paths that save time and reduce picker fatigue.*

### Context

This feature is the **foundation** for all route optimization in the system. The accuracy of the distance matrix **directly determines** the quality of optimization results. An inaccurate distance model would lead to:
- Inefficient routes that look optimal mathematically but are impractical in reality
- Picker frustration from routes that ignore warehouse constraints
- Lost time savings from poor aisle crossing decisions

The implemented solution uses a **sophisticated WarehouseMetric** algorithm that models realistic picker movement, not simple geometric distance.

### Location Coverage

**IMPORTANT:** The distance matrix covers **pickable locations only**:
- **Included:** Places 002-082 (most rows), 002-085 (row 3) = 1,623 locations
- **Excluded:** Place 001 (permanently blocked, no goods stored) = 20 locations
- **Exception locations:** 82 locations (hydrants, temporarily blocked) at places 041-046
  - These are **INCLUDED** in the matrix (within the 002-085 range)
  - Can be filtered during route optimization if currently blocked

**Why exclude place 001?**
- No goods are ever stored at place 001 (permanently blocked)
- No picking operations ever occur there
- Saves ~20 locations from matrix (one per row, rows 3-22)
- Reduces matrix from 1,643×1,643 to 1,623×1,623 (~5% smaller, faster)

---

## 2. Acceptance Criteria (AC)

- [x] **AC1:** Given a list of locations with coordinates, when the distance matrix builder is run, then a 2D array representing the realistic picker distances between all locations is returned.
- [x] **AC2:** The distance calculation uses the **WarehouseMetric** algorithm that models realistic picker paths including:
  - Same aisle, same place = 0 distance (opposite sides simplification)
  - Same aisle, different places = direct walk along row
  - Different aisles = min(front exit path, rear exit path)
  - Coordinate reversal to align with Point_0 at rear
- [x] **AC3:** Point_0 (packstation) distances are calculated on-demand using:
  - `get_point0_to_location_distance()` for route starts
  - `get_location_to_point0_distance()` for route ends
  - `calculate_route_distance_with_point0()` for complete routes
- [x] **AC4:** Builder Pattern implemented to separate:
  - **DistanceMatrixBuilder** (ADMIN: build and save matrix)
  - **DistanceMatrix** (RUNTIME: load and use precomputed matrix)
- [x] **AC5:** Strategy Pattern allows pluggable distance metrics:
  - ManhattanMetric (simple L1 distance)
  - WarehouseMetric (realistic picker paths) - **DEFAULT**
- [x] **AC6:** Performance optimizations implemented:
  - Pre-computation cache (30x speedup: 2.85ms → <0.1ms per calculation)
  - Chunked building for low-RAM systems (safe with 2GB RAM)
  - Matrix persistence to disk (<1 second load time)
  - **Fast Lookup Map:** O(1) location data access in On-Demand mode
- [x] **AC7:** All unit tests pass with > 80% coverage.
- [x] **AC8:** Documentation is complete and accurate (this document).
- [x] **AC9:** Hybrid Calculation Mode implemented:
  - **MATRIX:** Precomputed (High RAM, Fast Access)
  - **ON_DEMAND:** Calculated on-the-fly (Low RAM, Scalable)

---

## 3. Data Model and Structures

### 3.1. Data Sources

**Source Type:** Internal (Converted locations from `converters.py` + warehouse configuration)

**Required Inputs:**
1. **layout_main_reference.csv**: Location reference data
   - Columns: `SP_NR`, `ROW_NR`, `PLACE_NR`, `CENTER_CM`
   - Contains coordinates from FRONT perspective (place 002 = 50cm)

2. **warehouse_setup.yaml**: Warehouse configuration
   - `front_offset_m`: Distance from aisle exit to front corridor (1.6m)
   - `rear_offset_m`: Distance from aisle exit to rear corridor (1.6m)
   - `location_start`: Front-most place number (002)
   - `location_end`: Maximum place number for row 3 (085 - longest row)
   - `location_end_default`: Maximum place number for rows 4-22 (082)
   - `aisle_distances`: Y-distances from Point_0 to each aisle entry

3. **Location List**: Array of pickable location IDs (e.g., `['WW1-04-A-015', ...]`)

### 3.2. Data Structures

**Distance Matrix:**
```python
matrix: np.ndarray           # Shape: (N, N) where N = number of locations
                             # matrix[i][j] = distance from location[i] to location[j] in cm
                             # Size: ~21MB for 1623×1623 locations (pickable 002-082/085, excludes place 001)
                             # Previous: ~21MB for 1623×1623 (pickable only)
```

**Metadata:**
```json
{
  "timestamp": "2025-11-14T10:30:00",
  "num_locations": 1623,
  "matrix_shape": [1623, 1623],
  "locations": ["WW1-03-A-001", "WW1-03-A-002", ...],
  "location_index": {"WW1-03-A-001": 0, "WW1-03-A-002": 1, ...},
  "warehouse_config": {
    "front_offset_cm": 160.0,
    "rear_offset_cm": 160.0,
    "location_start": 2,
    "location_end": 85
  },
  "aisle_distances_m": {
    "aisle_2": 10.5,
    "aisle_3": 13.2,
    ...
  }
}
```

---

## 4. Business Logic (Algorithm)

### 4.1. Warehouse Physical Model

**Physical Aisle Structure:**
- Physical aisle = 2 back-to-back rows
- Formula: `aisle_number = (row_number + 1) // 2`
- Example: Aisle 2 contains Rows 3 and 4

**Coordinate System:**
- **Original** (layout_main_reference.csv): Coordinates from FRONT
  - Place 002 (front) ≈ 50cm
  - Place 082 (rear) ≈ 7490cm
- **Reversed** (for distance calculations): Coordinates from REAR
  - Place 002 (front) ≈ 7490cm
  - Place 082 (rear) ≈ 50cm
  - Formula: `reversed = min + (max - original)`
- **Point_0 Location**: At REAR of warehouse (place 082/085 side)

**Picker Movement Constraints:**
- Cannot cross between aisles mid-aisle
- Must exit at front (002) or rear (082/085) to change aisles
- Chooses shorter exit path automatically

### 4.2. Distance Calculation Rules (Hierarchical)

#### **Rule 1: Same Aisle, Same Place → Distance = 0**

**When:** Both locations in same physical aisle AND same place number

**Example:**
- Location 1: `WW1-03-A-015` (Row 3, Aisle 2, Place 15)
- Location 2: `WW1-04-A-015` (Row 4, Aisle 2, Place 15)
- **Distance: 0 cm**

**Rationale:** Simplified model - picker crosses aisle axis, time negligible

**Code:** `distance_matrix.py:247-272` (are_opposite_sides_same_aisle)

---

#### **Rule 2: Same Aisle, Different Places → Direct Distance**

**When:** Both locations in same physical aisle BUT different place numbers

**Calculation:**
```
distance = |center_cm_1 - center_cm_2|
```
Where `center_cm` values are **REVERSED** coordinates (from rear perspective)

**Example:**
- Location 1: `WW1-03-A-010` (Aisle 2, Place 10)
- Location 2: `WW1-04-A-020` (Aisle 2, Place 20)
- Distance: Direct walk along row using reversed coordinates

**Code:** `distance_matrix.py:433-434`

---

#### **Rule 3: Different Aisles → Min(Front Path, Rear Path)**

**When:** Locations in different physical aisles

**Calculation:**
Two paths are computed and the shorter one is chosen:

**Path A: Exit at Front (Place 002)**
```
path_front = distance_to_front_1
           + front_offset
           + corridor_distance
           + front_offset
           + distance_from_front_2
```

**Path B: Exit at Rear (Place 082/085)**
```
path_rear = distance_to_rear_1
          + rear_offset
          + corridor_distance
          + rear_offset
          + distance_from_rear_2
```

**Final Result:**
```
distance = min(path_front, path_rear)
```

**Corridor Distance:**
```python
aisle1_distance = aisle_distances[f"aisle_{aisle1_num}"]  # From Point_0
aisle2_distance = aisle_distances[f"aisle_{aisle2_num}"]  # From Point_0
corridor_distance = abs(aisle2_distance - aisle1_distance)
```

**Code:** `distance_matrix.py:496-579`

---

### 4.3. Point_0 Distance Calculations

Point_0 is the packstation located at the **REAR** of the warehouse.

#### **Route Start: Point_0 → Location**

**Calculation:**
```
distance = aisle_entry_distance    # From Point_0 to aisle (Y-axis)
         + rear_offset             # Enter aisle from rear
         + distance_along_row      # Walk to location (X-axis, reversed coords)
```

**Code:** `distance_matrix.py:1096-1171` (get_point0_to_location_distance)

---

#### **Route End: Location → Point_0**

**Calculation:**
```
distance = distance_to_rear        # Walk to rear exit (X-axis, original coords)
         + rear_offset             # Exit aisle at rear
         + aisle_entry_distance    # Return to Point_0 (Y-axis)
```

**Code:** `distance_matrix.py:1173-1246` (get_location_to_point0_distance)

---

#### **Complete Route: Point_0 → Locations → Point_0**

**Calculation:**
```
total = start_distance             # Point_0 → first_location
      + picking_distance           # Sum of all location-to-location distances
      + end_distance               # last_location → Point_0
```

**Returns:**
```python
{
  'start_distance': float,        # cm
  'picking_distance': float,      # cm
  'end_distance': float,          # cm
  'total_distance': float,        # cm
  'num_locations': int
}
```

**Code:** `distance_matrix.py:1248-1323` (calculate_route_distance_with_point0)

---

## 5. Technical Implementation

### 5.1. Architecture: Builder Pattern

**Problem Solved:** Original `DistanceMatrix` class violated Single Responsibility Principle by mixing ADMIN operations (build matrix) with RUNTIME operations (use matrix).

**Solution:** Separate into two classes with clear responsibilities.

#### **DistanceMatrixBuilder** (ADMIN Operations)

**File:** `src/liewood_wave_optimizer/optimization/distance_matrix_builder.py`

**Responsibilities:**
- Build distance matrix in RAM
- Build distance matrix in chunks (memory-efficient)
- Save matrix to disk
- Inject distance metric strategy

**Usage:**
```python
from optimization.distance_matrix_builder import DistanceMatrixBuilder

# Initialize builder
builder = DistanceMatrixBuilder(
    warehouse_config=config,
    layout_main_df=layout_df,
    aisle_distances=aisle_distances,
    metric_name='warehouse'  # or 'manhattan'
)

# Build and save matrix
matrix = builder.build(
    locations=all_locations,
    output_dir=Path("data/processed"),
    chunked=True,      # For low-RAM systems
    chunk_size=100     # Process 100 rows at a time
)
```

**When to Use:** Initial setup, layout changes, warehouse reconfiguration

---

#### **DistanceMatrix** (RUNTIME Operations)

**File:** `src/liewood_wave_optimizer/optimization/distance_matrix.py`

**Responsibilities:**
- Load precomputed matrix from disk
- Fast distance lookups
- Point_0 distance calculations
- Route distance calculations

**Usage:**
```python
from optimization.distance_matrix import DistanceMatrix
from pathlib import Path

# Load precomputed matrix (fast: <1 second)
dm = DistanceMatrix.load_from_disk(Path("data/processed"))

# Get location-to-location distance
distance = dm.get_distance_from_matrix("WW1-06-A-082", "WW1-22-A-075")
# Returns: 4103.0 cm (41.03 m)

# Calculate Point_0 distances
start_dist = dm.get_point0_to_location_distance("WW1-06-A-082")
end_dist = dm.get_location_to_point0_distance("WW1-22-A-075")

# Calculate complete route
route = ["WW1-06-A-082", "WW1-10-A-050", "WW1-22-A-075"]
result = dm.calculate_route_distance_with_point0(route)
print(f"Total route: {result['total_distance']/100:.2f}m")
```

**When to Use:** Every application start, every test run, every optimization

---

### 5.2. Architecture: Strategy Pattern

**Problem Solved:** Allow different distance calculation algorithms without modifying core code.

**Implementation:**

```python
# Base class
class AbstractDistanceMetric(ABC):
    @abstractmethod
    def calculate_distance(self, loc1, loc2) -> float:
        pass

# Concrete strategies
class ManhattanMetric(AbstractDistanceMetric):
    """Simple L1 distance: |x2-x1| + |y2-y1|"""
    def calculate_distance(self, coord1, coord2) -> float:
        return abs(coord1[0] - coord2[0]) + abs(coord1[1] - coord2[1])

class WarehouseMetric(AbstractDistanceMetric):
    """Realistic picker paths with aisle constraints"""
    def calculate_distance(self, loc1, loc2) -> float:
        # Implements Rules 1, 2, 3 described above
        ...

class NumbaWarehouseMetric(WarehouseMetric):
    """JIT-compiled version of WarehouseMetric - 333.9× faster"""
    # Uses Numba @njit(parallel=True) compilation
    # Identical results to Python WarehouseMetric
    # Auto-detected and enabled if numba available
```

**Dependency Injection:**
```python
metric = WarehouseMetric(layout_df, config)
dm = DistanceMatrix(metric=metric, ...)
```

**Adding New Metrics:**
1. Create new class inheriting from `AbstractDistanceMetric`
2. Implement `calculate_distance()` method
3. Add to factory method in `DistanceMatrixBuilder._create_metric()`
4. Configure in `warehouse_setup.yaml`: `distance_params.metric: "new_metric"`

**Code:** `src/liewood_wave_optimizer/optimization/distance_metrics/`

---

### 5.3. Performance Optimizations

#### **1. Pre-computation Cache**

**Problem:** Repeated DataFrame lookups are slow (2.85ms per calculation)

**Solution:** Pre-compute all location data once before building matrix

**Implementation:**
```python
def _precompute_location_data(self, locations: List[str]) -> None:
    # Cache parsed location data (row, aisle, place)
    # Cache reversed coordinates
    # Cache row min/max values
    ...
```

**Result:** 30x speedup (<0.1ms per calculation)

**Code:** `distance_matrix.py:611-674`

---

#### **2. Chunked Building**

**Problem:** Building 1623×1623 matrix requires ~24MB RAM, crashes on low-RAM systems

**Solution:** Memory-mapped files + chunked processing

**Implementation:**
```python
matrix = builder.create_location_distance_matrix_chunked(
    locations=all_locations,
    chunk_size=100,         # Process 100 rows at a time
    allow_resume=True       # Can resume after interruption
)
```

**Features:**
- Memory-mapped array lives on disk (minimal RAM usage)
- Processes locations in chunks
- Shows progress with ETA
- Can resume if interrupted (Ctrl+C)
- Validates chunk integrity

**Safe For:** Systems with 2GB RAM

**Code:** `distance_matrix.py:775-1036`

---

#### **3. Matrix Persistence**

**Files Created:**
- `distance_matrix.npy`: Binary numpy array (~21MB for 1623 locations)
- `distance_matrix_meta.json`: Metadata (locations, config, aisle distances)
- `location_index.json`: Fast lookup (SP_NR → matrix index)

**Load Performance:**
- **Build time:** 1.2-6.2 minutes (with cache) for 1623 locations (pickable 002-082/085, excludes place 001)
- **Load time:** <1 second
- **Memory:** ~26MB (same as build, but instant load)

**Code:** `distance_matrix.py:1445-1538` (save), `distance_matrix.py:1539-1652` (load)

---

### 5.4. Hybrid Calculation Modes (New in v2.1)

The system now supports two runtime calculation modes, switchable via Admin UI or config:

#### **1. MATRIX Mode (Default)**
- **Mechanism:** Loads precomputed `distance_matrix.npy` into RAM.
- **Pros:** Extremely fast lookups (nanoseconds).
- **Cons:** High memory usage (O(N²)).
- **Best for:** Current scale (1,623 locations), production speed.

#### **2. ON_DEMAND Mode**
- **Mechanism:** Calculates distance mathematically on-the-fly using `WarehouseMetric` with Fast Lookup Map.
- **Pros:** Minimal memory usage (O(N)), instant startup, no build step required.
- **Cons:** Slower per-call performance (microseconds vs nanoseconds).
- **Best for:** Large scale (>5,000 locations), testing layout changes, CI/CD.

**Optimization:** `WarehouseMetric` now uses a hash map for O(1) location data access, eliminating slow DataFrame lookups during on-demand calculations.

---

### 5.6. Numba JIT Optimization (Production - 2025-11-28)

**Status:** ✅ PRODUCTION READY

#### Performance Achievement

- **Build Time:** 202s → 0.64s (333.9× speedup)
- **Matrix Size:** 1,623×1,623 locations
- **Validation:** 39,800 test cases passed (100% accuracy)
- **Parallelization:** Uses all CPU cores via `@numba.njit(parallel=True)`

#### NumbaWarehouseMetric Implementation

**File:** `src/liewood_wave_optimizer/optimization/distance_metrics/numba_metric.py`
**Class:** `NumbaWarehouseMetric` (inherits from `WarehouseMetric`)
**Pattern:** Strategy Pattern - drop-in replacement for WarehouseMetric

**Key Features:**

1. **Pre-processing:** Converts DataFrames to optimized NumPy arrays
2. **JIT Compilation:** Core distance logic compiled to machine code
3. **Parallelization:** Matrix construction uses all CPU cores
4. **Compatibility:** 100% identical results to Python implementation
5. **Fallback:** Seamless fallback if Numba not installed

**Auto-Detection Logic:**

```python
# In DistanceMatrixBuilder (lines 100-106)
if metric_name == 'warehouse':
    try:
        import numba
        logger.info("🚀 Numba detected! Upgrading metric: warehouse -> numba")
        metric_name = 'numba'
    except ImportError:
        pass  # Fall back to Python WarehouseMetric
```

**Documentation:**

- Full analysis: `docs/05-analysis/DISTANCE_MATRIX_NUMBA_OPTIMIZATION.md`
- Efficiency report: `docs/05-analysis/EFFICIENCY_ANALYSIS_2025-11-28.md`

**⚠️ CRITICAL WARNING:**

Do NOT refactor without:
1. Reading DISTANCE_MATRIX_NUMBA_OPTIMIZATION.md
2. Validating performance impact with benchmarks
3. Confirming 333.9× speedup is preserved

---

### 5.7. File Structure

```
liewood_wave_optimizer/
├── optimization/
│   ├── distance_matrix.py              # Runtime operations (load, use)
│   ├── distance_matrix_builder.py      # Admin operations (build, save)
│   └── distance_metrics/
│       ├── __init__.py
│       ├── base.py                      # AbstractDistanceMetric
│       ├── concrete_metrics.py          # ManhattanMetric, WarehouseMetric
│       └── numba_metric.py              # NumbaWarehouseMetric (333.9× faster)
└── tests/
    ├── test_distance_matrix_builder.py  # Builder tests
    ├── test_distance_metrics.py         # Strategy tests
    └── distance_matrix_validation/
        ├── test_distance_calculations.py
        └── test_distance_matrix_comprehensive.py
```

---

## 6. Configuration

### 6.1. Warehouse Setup (warehouse_setup.yaml)

```yaml
warehouse_params:
  front_offset_m: 1.6          # Distance from aisle exit to front corridor
  rear_offset_m: 1.6           # Distance from aisle exit to rear corridor
  location_start: '002'        # Front-most place number
  location_end: 85             # Rear-most place number
  row_min: 3                   # First pickable row
  row_max: 22                  # Last pickable row

aisle_distances:               # Y-distances from Point_0 to aisle entries (meters)
  aisle_2: 10.5
  aisle_3: 13.2
  aisle_4: 15.9
  # ... (one entry per aisle)

distance_params:
  metric: 'warehouse'          # 'warehouse' or 'manhattan'
  use_cache: true              # Enable pre-computation cache
  chunked_building: true       # Use chunked building for safety
  chunk_size: 100              # Rows per chunk
```

---

## 7. Testing Strategy

### 7.1. Unit Tests

**Coverage Target:** > 80%

**Test Files:**
- `tests/test_distance_matrix_builder.py`: Builder pattern tests
- `tests/test_distance_metrics.py`: Strategy pattern tests
- `tests/test_distance_matrix_optimization.py`: Performance tests

**Key Test Cases:**
- ✅ Rule 1: Same aisle, same place = 0
- ✅ Rule 2: Same aisle, different places = direct distance
- ✅ Rule 3: Different aisles = min(front, rear) path
- ✅ Coordinate reversal correctness
- ✅ Point_0 distance calculations
- ✅ Matrix symmetry (if applicable)
- ✅ Edge cases (first/last place, special rows)

---

### 7.2. Integration Tests

**Test Files:**
- `tests/distance_matrix_validation/test_distance_calculations.py`
- `tests/distance_matrix_validation/test_distance_matrix_comprehensive.py`

**Test Scenarios:**
- Build full 1623×1623 matrix (includes exception locations)
- Save and load matrix
- Calculate complete routes with Point_0
- Performance benchmarks
- Memory usage validation
- Verify blocked locations are included and distances calculated correctly

---

### 7.3. Validation Tests

**Manual Validation:**
- Compare calculated distances with manual measurements
- Verify route optimality with real warehouse data
- Picker feedback on route realism

---

## 8. Performance Specifications

### 8.1. Build Performance

**For 1623 locations (1623×1623 matrix, includes exceptions):**

#### Python WarehouseMetric (Baseline)
- **With cache:** 1.2-6.2 minutes
- **Without cache:** 140 minutes (not recommended)
- **Memory:** ~24MB for matrix + temporary working memory
- **Disk space:** ~24MB for saved matrix files

#### NumbaWarehouseMetric (Production - 2025-11-28)
- **Build time:** 0.64s (333.9× speedup from 202s baseline)
- **Memory:** ~24MB (same as Python)
- **Validation:** 39,800 test cases, 100% accuracy
- **Parallelization:** Uses all available CPU cores

**Previous (1623 pickable-only):**
- **With cache:** 1-5 minutes
- **Memory:** ~21MB
- **Increase:** +23.5% build time, +23% memory (O(N²) complexity)

---

### 8.2. Runtime Performance

**Load Time:** <1 second
**Memory:** ~26MB (loaded matrix with blocked locations)
**Lookup Speed:** O(1) - direct array access
**Route Calculation:** O(N) where N = number of locations in route

**Note:** Blocked locations can be filtered during route optimization if needed.

---

### 8.3. Numba Optimization Benchmarks (2025-11-28)

| Metric | Python Baseline | Numba Optimized | Speedup |
|--------|----------------|-----------------|---------|
| Build time (1,623 locations) | 202.0s | 0.64s | 333.9× |
| Memory usage | ~24MB | ~24MB | Same |
| Accuracy | 100% | 100% | Identical |
| Test cases validated | 39,800 | 39,800 | All pass |
| CPU utilization | Single-core | Multi-core (parallel) | All cores |

**Benchmark Environment:**
- Matrix size: 1,623×1,623 locations
- Test suite: Full validation (all distance calculation rules)
- Hardware: Multi-core CPU (parallelization enabled)

---

## 9. Maintenance & Evolution

### 9.1. Adding New Distance Metrics

**Steps:**
1. Create new class in `distance_metrics/concrete_metrics.py`
2. Inherit from `AbstractDistanceMetric`
3. Implement `calculate_distance()` method
4. Add to `DistanceMatrixBuilder._create_metric()` factory
5. Document in configuration section
6. Add tests

**Example:**
```python
class EuclideanMetric(AbstractDistanceMetric):
    """Straight-line distance (unrealistic for warehouse)"""
    def calculate_distance(self, coord1, coord2) -> float:
        return math.sqrt((coord1[0]-coord2[0])**2 + (coord1[1]-coord2[1])**2)
```

---

### 9.2. Warehouse Layout Changes

**When layout changes (new aisles, different dimensions):**

1. Regenerate `layout_main_reference.csv`:
   - **For ALL locations** (1,804 total: pickable + blocked):
     ```bash
     python scripts/all_locations_layout_main_reference.py
     ```
   - **For pickable-only** (1,623 total):
     ```bash
     python scripts/unblocked_only_layout_main_reference.py
     ```
2. Update `warehouse_setup.yaml` with new aisle distances
3. Rebuild distance matrix:
   ```bash
   python scripts/build_distance_matrix.py
   ```
4. Validate with test routes
5. Deploy new matrix files

**Rebuild Frequency:** Only when physical layout changes (rare)

**Note on Blocked Locations:** The matrix includes ALL warehouse locations (including blocked ones) for complete coverage. This allows flexibility if blocked locations become available, and simplifies route optimization logic. Blocked locations can be filtered during optimization if needed.

---

### 9.3. Known Limitations

1. **Simplified opposite-side model:** Same aisle, same place = 0 distance
   - Reality: Small crossing time exists
   - Impact: Negligible in practice (seconds vs minutes saved)

2. **Static aisle blocking:** Doesn't account for temporarily blocked aisles
   - Mitigation: Manual route adjustment in UI

3. **No congestion modeling:** Assumes picker is alone
   - Future: Multi-picker congestion model

---

## 10. References

### 10.1. Related Documents

- **Audit Report:** `docs/5_sessions/DISTANCE_MATRIX_AUDIT_2025-11-11.md`
- **Algorithm Mapping:** `docs/2_specs/features/ALGORITHM_MAPPING.md`
- **Design Patterns:** `docs/1_project/DESIGN_PATTERNS_AUDIT.md`
- **Developer Guide:** `docs/3_guides/DEVELOPER_GUIDE.md`

---

### 10.2. Code References

**Core Implementation:**
- `distance_matrix.py:247-272`: Rule 1 (same aisle, same place)
- `distance_matrix.py:433-434`: Rule 2 (same aisle, different places)
- `distance_matrix.py:496-579`: Rule 3 (different aisles, cross-aisle distance)
- `distance_matrix.py:1096-1171`: Point_0 → Location
- `distance_matrix.py:1173-1246`: Location → Point_0
- `distance_matrix.py:1248-1323`: Complete route with Point_0

**Pattern Implementation:**
- `distance_matrix_builder.py:44-340`: Builder Pattern
- `distance_metrics/base.py`: Strategy Pattern (AbstractDistanceMetric)
- `distance_metrics/concrete_metrics.py:93-319`: WarehouseMetric implementation

---

## Version History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2025-10-13 | Gemini | Initial specification (Manhattan metric) |
| 2.0 | 2025-11-11 | Tech Lead | Complete rewrite to document actual WarehouseMetric implementation, design patterns, performance optimizations, and Point_0 calculations |
| 2.1 | 2025-11-28 | Tech Lead | Numba JIT optimization (333.9× speedup) - Production |
| 2.2 | 2025-12-07 | Tech Lead | Documentation update: Added section 5.6 Numba optimization, updated performance specs, Strategy Pattern section |

---

## Approval

**Status:** ✅ **Implemented and Documented**

**Code Quality:** ⭐⭐⭐⭐⭐ (5/5) - Excellent architecture and implementation

**Documentation Accuracy:** ✅ Now matches actual implementation

**Recommended Actions:**
- ✅ Keep code as-is (already excellent)
- ✅ Use this updated specification for onboarding and reference
- ⚠️ Consider algorithm visualization diagrams (optional enhancement)
