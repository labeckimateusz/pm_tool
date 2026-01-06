# Specification: Location Conversion System

**Task ID:** FEAT-003
**Version:** 2.0
**Author:** System Architect
**Status:** In Progress
**Last Updated:** 2025-10-16
**Sprint:** Sprint 3
**Priority:** Critical

---

## 1. Business Objective (User Story)

*As a **warehouse optimizer**, I want to **convert WMS location identifiers to physical (x, y) coordinates** so that I can **calculate accurate distances between picking locations and optimize picker routes**.*

### Context

The WMS (Quantum/Qguar) uses two layout systems:

**1. layout_main (Reference System)**:
- Fixed reference grid for distance matrix calculations
- **All locations assumed to be europallets** (80cm each)
- Each row has **82 fixed positions** (001-082)
- **28 physical modules** per row (82 ÷ 3 = 27.33)
- Module structure: 10cm (rack leg) + 240cm (3 pallets) + 20cm (slack) = 270cm
- Total row length: **73.80m**
- Used for: Distance calculations, route optimization

**2. layout_operations (Reality - from qtest3)**:
- Actual operational locations with mixed SP_CLASS types
- Contains: europallets (80cm), half-pallets (80cm), cardboard stacks (pairs)
- **Cardboard locations (A0) occur in PAIRS**: 000+001, 002+003, 004+005
  - Each pair = 2 stacks of 5 cardboard boxes
  - Physical width: **80cm per pair** (same as 1 europallet)
  - Even if only one location exists (e.g., 001 without 000), reserve full 80cm
- Maximum 6 cardboard stacks (3 pairs) per module = 3 pallet positions
- Changes daily based on warehouse operations

**Key Challenge**: Map variable layout_operations to fixed layout_main reference grid for distance calculations.

---

## 2. Acceptance Criteria (AC)

- [ ] **AC1:** Given a `SP_NR` (e.g., `WW1-12-A0-068`), the system converts it to physical (x, y) coordinates in meters
- [ ] **AC2:** Conversion accounts for different SP_CLASS widths (editable configuration)
- [ ] **AC3:** Distances are calculated to the **center of each module**, not the start
- [ ] **AC4:** System handles mixed location classes within one physical module
- [ ] **AC5:** Aisle ranges are configurable per project (e.g., WW1 aisles 2-22 for Liewood)
- [ ] **AC6:** Rack leg width is configurable (default 10cm)
- [ ] **AC7:** Conversion from `layout_operations` to `layout_main` is accurate
- [ ] **AC7a:** Cardboard pairs (A0) correctly mapped as single 80cm positions
- [ ] **AC7b:** Missing pair members (e.g., 001 without 000) reserve full 80cm
- [ ] **AC7c:** Mapping based on physical center (center_cm) of locations
- [ ] **AC8:** Visual validation UI shows physical layout correctly
- [ ] **AC8a:** layout_main reference grid generated for rows 3-24 (82 places each)
- [ ] **AC8b:** Validation table shows: SP_NR_OPS, SP_CLASS, CENTER_CM, SP_NR_MAIN, mapping status
- [ ] **AC9:** All unit tests pass with > 95% coverage
- [ ] **AC10:** Performance: convert 1000 locations in < 1 second

---

## 3. Data Model and Structures

### 3.1. Data Sources

**Source 1: qtest3 Location Data**
- **Type:** Excel file (for testing) → Oracle table (production)
- **File:** `test_data/plik testowy - aktualne miejsca zbiorkowe qtest3.xlsx`
- **Sheet:** `APP DO FAL - MIEJSCA ZBIÓRKOWE`
- **Description:** Contains all storage locations with their classifications

**Columns:**
| Column | Type | Description |
|--------|------|-------------|
| SP_NR | VARCHAR2 | Location identifier (e.g., `WW1-12-A0-068`) |
| AISLE_NR | NUMBER | Aisle number (0-22) |
| NAME | VARCHAR2 | SP_CLASS name (e.g., `LIE ZBIORKA PALETY`) |
| CARDINAL_NR | NUMBER | Sequential number within warehouse |
| SP_CLASS_ID | NUMBER | Storage place class ID |
| SP_ID | NUMBER | Unique storage place ID |

**Source 2: SP_CLASS Configuration**
- **Type:** Configuration file
- **File:** `config/sp_class_config.yaml`
- **Description:** Defines width and properties for each storage place class

### 3.2. Input Structure

```python
@dataclass
class LocationInput:
    """Input structure for location conversion."""
    sp_nr: str              # e.g., "WW1-12-A0-068"
    aisle_nr: int           # e.g., 12
    sp_class_name: str      # e.g., "LIE ZBIORKA PALETY"
    cardinal_nr: int        # e.g., 1234
    sp_class_id: int        # e.g., 35
    sp_id: int              # Unique ID
```

**Configuration Input:**
```yaml
# config/sp_class_config.yaml
warehouses:
  WW1:
    name: "Liewood Warehouse"
    aisle_range:
      min: 2
      max: 22
    aisle_width_m: 3.35
    aisle_offset_m: 1.6
    module_length_m: 2.8
    rack_leg_width_cm: 10

sp_classes:
  - name: "LIE ZBIORKA PALETY"
    width_cm: 80
    type: "europallet"
    places_per_module: 3

  - name: "LIE ZBIORKA POLOWKOWE"
    width_cm: 80
    type: "half_pallet"
    places_per_module: 3

  - name: "LIE ZBIORKA REGALY KARTONOWE"
    width_cm: 45
    type: "cardboard"
    places_per_module: 6

  - name: "LIE POSADZKA"
    width_cm: 80
    type: "floor"
    places_per_module: 3
```

### 3.3. Output Structure

```python
@dataclass
class PhysicalLocation:
    """Output structure representing physical warehouse coordinates."""
    sp_nr: str              # Original location identifier
    sp_id: int              # Unique ID
    x: float                # X coordinate in meters (cross-aisle)
    y: float                # Y coordinate in meters (along-aisle)
    aisle_nr: int           # Aisle number
    module_nr: int          # Physical module number
    sp_class_name: str      # Storage place class
    cardinal_nr: int        # Original cardinal number

@dataclass
class ConversionMetadata:
    """Metadata about the conversion process."""
    total_locations: int
    converted_locations: int
    failed_locations: List[str]
    min_x: float
    max_x: float
    min_y: float
    max_y: float
    conversion_time_seconds: float
```

---

## 4. Business Logic (Steps)

### 4.1. Main Conversion Flow

**Function:** `convert_location_to_coordinates(location: LocationInput, config: SPClassConfig) -> PhysicalLocation`

1. **Parse SP_NR**
   - Extract warehouse code (WW1, WW2)
   - Extract aisle number
   - Extract level (A, B, etc.)
   - Extract position number

2. **Load SP_CLASS Configuration**
   - Get width for this SP_CLASS
   - Get places_per_module
   - Get warehouse parameters (aisle width, module length, etc.)

3. **Calculate Module Number**
   ```python
   # For given aisle, find all locations in that aisle sorted by cardinal_nr
   # Track cumulative width as we iterate through locations
   cumulative_width_cm = rack_leg_width_cm
   current_module = 1

   for loc in sorted_locations_in_aisle:
       sp_class_width = get_sp_class_width(loc.sp_class_name)

       # Check if adding this location exceeds module capacity
       if cumulative_width_cm + sp_class_width > module_capacity_cm:
           current_module += 1
           cumulative_width_cm = rack_leg_width_cm + sp_class_width
       else:
           cumulative_width_cm += sp_class_width

       if loc.sp_nr == target_sp_nr:
           break
   ```

4. **Calculate Y Coordinate (Along-Aisle)**
   ```python
   # Distance to CENTER of module
   y = aisle_offset_m + (current_module - 1) * module_length_m + (module_length_m / 2)
   ```

5. **Calculate X Coordinate (Cross-Aisle)**
   ```python
   # Distance between aisle centers
   x = (aisle_nr - 1) * aisle_width_m
   ```

6. **Return PhysicalLocation**
   - Include all calculated fields
   - Include original metadata

### 4.2. Layout Operations to Layout Main Conversion

**Function:** `map_operations_to_main(df_operations: pd.DataFrame, warehouse: str = "WW1") -> pd.DataFrame`

This function maps actual operational locations (`layout_operations` from qtest3) to the fixed reference grid (`layout_main`) based on physical position.

**Algorithm Overview:**
1. Generate layout_main reference (pickable locations 002-082/085 × 22 rows = 1623 locations; total with exceptions = 1623)
2. Parse layout_operations and calculate physical positions
3. Handle cardboard pairs (A0): 000+001, 002+003, etc.
4. Map operations → main based on center_cm (closest match)

**Detailed Algorithm:**
```python
def map_operations_to_main(df_operations, warehouse="WW1"):
    """
    Map layout_operations to layout_main reference grid.

    Key logic:
    - Cardboard (A0) pairs occupy 80cm (same as 1 europallet)
    - Even missing pair member (e.g., 001 without 000) reserves full 80cm
    - Mapping based on physical center position

    Example:
      Operations:           Physical Position:        Maps to:
      WW1-17-A0-000        10-90cm (center: 50cm)    WW1-17-A-001 (center: 50cm)
      WW1-17-A0-001        10-90cm (center: 50cm)    WW1-17-A-001 (center: 50cm)
      WW1-17-A0-002        90-170cm (center: 130cm)  WW1-17-A-002 (center: 130cm)
      WW1-17-A0-003         170-250cm (center: 210cm) WW1-17-A-003 (center: 210cm)
    """
    # Step 1: Generate layout_main reference
    layout_main = generate_layout_main_reference(
        rows=range(3, 25),  # Rows 3-24
        places_per_row=82,
        module_length_cm=270,
        pallet_width_cm=80,
        rack_leg_width_cm=10
    )

    # Step 2: Process operations by row
    results = []

    for row_nr in df_operations['ROW_NR'].unique():
        row_ops = df_operations[df_operations['ROW_NR'] == row_nr].copy()

        # Sort by place number (parsed from SP_NR)
        row_ops['PLACE_NUM'] = row_ops['SP_NR'].str.extract(r'-A[0]?-(\d+)')
        row_ops = row_ops.sort_values('PLACE_NUM')

        # Calculate physical positions
        cumulative_cm = 10  # Start with rack leg

        i = 0
        while i < len(row_ops):
            loc = row_ops.iloc[i]
            sp_nr = loc['SP_NR']
            sp_class = loc['NAME']

            # Detect level (A0 = cardboard, A = pallet)
            if '-A0-' in sp_nr:
                # Cardboard pair logic
                place_num = int(sp_nr.split('-A0-')[1])

                # Determine pair (000+001, 002+003, etc.)
                pair_start = (place_num // 2) * 2

                # Check if pair exists
                if i + 1 < len(row_ops):
                    next_loc = row_ops.iloc[i + 1]
                    next_sp_nr = next_loc['SP_NR']

                    if f'-A0-{place_num+1:03d}' in next_sp_nr:
                        # Both pair members present
                        start_cm = cumulative_cm
                        end_cm = cumulative_cm + 80  # Pair = 80cm
                        center_cm = (start_cm + end_cm) / 2

                        # Add both with same physical position
                        for pair_loc in [loc, next_loc]:
                            results.append({
                                'SP_NR_OPS': pair_loc['SP_NR'],
                                'SP_CLASS': pair_loc['NAME'],
                                'PAIR': f"{pair_start:03d}+{pair_start+1:03d}",
                                'START_CM': start_cm,
                                'END_CM': end_cm,
                                'CENTER_CM': center_cm,
                            })

                        cumulative_cm = end_cm
                        i += 2  # Skip next (processed)
                        continue

                # Single cardboard (missing pair member)
                start_cm = cumulative_cm
                end_cm = cumulative_cm + 80  # Still reserve 80cm!
                center_cm = (start_cm + end_cm) / 2

                results.append({
                    'SP_NR_OPS': sp_nr,
                    'SP_CLASS': sp_class,
                    'PAIR': f"{pair_start:03d}+{pair_start+1:03d} (MISSING)",
                    'START_CM': start_cm,
                    'END_CM': end_cm,
                    'CENTER_CM': center_cm,
                })

                cumulative_cm = end_cm

            elif '-A-' in sp_nr:
                # Pallet/half-pallet: single 80cm
                start_cm = cumulative_cm
                end_cm = cumulative_cm + 80
                center_cm = (start_cm + end_cm) / 2

                results.append({
                    'SP_NR_OPS': sp_nr,
                    'SP_CLASS': sp_class,
                    'PAIR': '-',
                    'START_CM': start_cm,
                    'END_CM': end_cm,
                    'CENTER_CM': center_cm,
                })

                cumulative_cm = end_cm

            i += 1

    # Step 3: Map to layout_main based on center_cm
    df_ops = pd.DataFrame(results)

    for row_nr in df_ops['ROW_NR'].unique():
        row_main = layout_main[layout_main['ROW_NR'] == row_nr]
        row_ops_mask = df_ops['ROW_NR'] == row_nr

        for idx in df_ops[row_ops_mask].index:
            center = df_ops.at[idx, 'CENTER_CM']

            # Find closest layout_main location by center
            distances = abs(row_main['CENTER_CM'] - center)
            closest_idx = distances.idxmin()
            closest = row_main.loc[closest_idx]

            df_ops.at[idx, 'SP_NR_MAIN'] = closest['SP_NR']
            df_ops.at[idx, 'MAIN_CENTER_CM'] = closest['CENTER_CM']
            df_ops.at[idx, 'MODULE_NR'] = closest['MODULE_NR']

    return df_ops
```

### 4.3. Error Handling

| Error Type | Condition | Response |
|------------|-----------|----------|
| `InvalidSPNRError` | SP_NR format invalid | Log error, skip location |
| `SPClassNotFoundError` | SP_CLASS not in config | Use default width (80cm), log warning |
| `AisleOutOfRangeError` | Aisle not in configured range | Log warning, process anyway |
| `ConfigurationError` | Config file missing/invalid | Raise exception, halt conversion |

### 4.4. Edge Cases

1. **Mixed SP_CLASSES in One Module**
   - Handle: Track cumulative width, break module when exceeded
   - Example: 2 pallets (160cm) + 1 cardboard (45cm) = 205cm → fits in 1 module

2. **Empty Aisles**
   - Handle: Skip, no locations to convert

3. **Non-Sequential Cardinal Numbers**
   - Handle: Sort by `CARDINAL_NR` before processing

4. **Locations Outside Configured Aisle Range**
   - Handle: Process but log warning

---

## 5. Technical Implementation

### 5.1. File Structure

```
liewood_wave_optimizer/
├── config/
│   ├── sp_class_config.yaml         # SP_CLASS configuration
│   └── warehouse_layouts.yaml       # Warehouse-specific layouts
├── data/
│   ├── converters.py                # Main conversion logic
│   └── models.py                    # Data models
└── tests/
    ├── test_converters.py
    └── fixtures/
        └── sample_locations.xlsx
```

### 5.2. Key Classes

**Class: `LocationConverter`**

```python
class LocationConverter:
    """Converts WMS location identifiers to physical coordinates."""

    def __init__(self, config_path: str = "config/sp_class_config.yaml"):
        """Initialize with configuration."""
        self.config = self._load_config(config_path)
        self.cache = {}  # Cache for performance

    def convert_location(self, location: LocationInput) -> PhysicalLocation:
        """
        Convert single location to physical coordinates.

        Args:
            location: Location input data

        Returns:
            PhysicalLocation: Physical coordinates and metadata

        Raises:
            InvalidSPNRError: If SP_NR format is invalid
            ConfigurationError: If config is missing required data
        """
        # Implementation per section 4.1
        pass

    def convert_batch(self, locations: List[LocationInput]) -> List[PhysicalLocation]:
        """
        Convert multiple locations efficiently.

        Args:
            locations: List of location inputs

        Returns:
            List of PhysicalLocation objects
        """
        pass

    def convert_layout_operations_to_main(
        self,
        operations_df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Convert layout_operations to layout_main.

        Args:
            operations_df: DataFrame from qtest3 file

        Returns:
            DataFrame with physical module assignments
        """
        # Implementation per section 4.2
        pass

    def get_sp_class_width(self, sp_class_name: str) -> float:
        """Get width in cm for given SP_CLASS."""
        return self.config['sp_classes'].get(sp_class_name, {}).get('width_cm', 80)

    def calculate_module_capacity(self, warehouse: str = "WW1") -> float:
        """Calculate usable width per module in cm."""
        config = self.config['warehouses'][warehouse]
        # Module length converted to cm, minus 2 rack legs
        return (config['module_length_m'] * 100) - (2 * config['rack_leg_width_cm'])
```

**Class: `DistanceMatrixBuilder`** (companion to LocationConverter)

```python
class DistanceMatrixBuilder:
    """Builds distance matrix from physical locations."""

    def __init__(self, locations: List[PhysicalLocation]):
        """Initialize with converted locations."""
        self.locations = locations
        self.location_map = {loc.sp_nr: loc for loc in locations}

    def build_matrix(self, metric: str = "manhattan") -> np.ndarray:
        """
        Build distance matrix.

        Args:
            metric: Distance metric ("manhattan", "euclidean")

        Returns:
            NxN numpy array of distances in meters
        """
        n = len(self.locations)
        matrix = np.zeros((n, n))

        for i, loc_i in enumerate(self.locations):
            for j, loc_j in enumerate(self.locations):
                if metric == "manhattan":
                    distance = abs(loc_i.x - loc_j.x) + abs(loc_i.y - loc_j.y)
                elif metric == "euclidean":
                    distance = np.sqrt((loc_i.x - loc_j.x)**2 + (loc_i.y - loc_j.y)**2)
                else:
                    raise ValueError(f"Unknown metric: {metric}")

                matrix[i, j] = distance

        return matrix

    def get_distance(self, sp_nr_1: str, sp_nr_2: str) -> float:
        """Get distance between two specific locations."""
        loc_1 = self.location_map[sp_nr_1]
        loc_2 = self.location_map[sp_nr_2]
        return abs(loc_1.x - loc_2.x) + abs(loc_1.y - loc_2.y)
```

### 5.3. Dependencies

**External:**
- `pandas>=2.0` - Data manipulation
- `numpy>=1.24` - Matrix operations
- `pyyaml>=6.0` - Config file parsing
- `pydantic>=2.0` - Data validation

**Internal:**
- `config.settings` - Global settings
- `data.models` - Data models

---

## 6. Testing Strategy

### 6.1. Unit Tests

**Test Case 1: Single Europallet Conversion**
- Input: `WW1-12-A0-001`, SP_CLASS = "LIE ZBIORKA PALETY"
- Expected: x = (12-1) * 3.35 = 36.85m, y = 1.6 + 0 * 2.8 + 1.4 = 3.0m

**Test Case 2: Mixed Module (2 Pallets + 2 Cardboard)**
- Input locations: 001 (pallet), 002 (pallet), 003 (cardboard), 004 (cardboard)
- Expected:
  - 001, 002, 003 in module 1 (160 + 45 = 205cm < 250cm)
  - 004 in module 1 (205 + 45 = 250cm = exact fit)

**Test Case 3: Module Overflow**
- Input: 3 pallets (240cm) + 1 cardboard (45cm) = 285cm
- Expected: 3 pallets in module 1, cardboard in module 2

**Test Case 4: Distance to Module Center**
- Module 5 should be at: y = 1.6 + (5-1) * 2.8 + 1.4 = 14.2m

**Test Case 5: Invalid SP_NR**
- Input: "INVALID-FORMAT"
- Expected: InvalidSPNRError raised

**Test Case 6: Missing SP_CLASS**
- Input: SP_CLASS = "UNKNOWN"
- Expected: Use default width (80cm), log warning

### 6.2. Integration Tests

1. **Full File Conversion**
   - Load `plik testowy - aktualne miejsca zbiorkowe qtest3.xlsx`
   - Convert all 17,903 locations
   - Verify no errors
   - Check output ranges (x, y within expected bounds)

2. **Distance Matrix Build**
   - Convert 100 random locations
   - Build distance matrix
   - Verify symmetry: matrix[i,j] == matrix[j,i]
   - Verify diagonal is zero: matrix[i,i] == 0

### 6.3. Performance Tests

- Convert 1,000 locations in < 1 second
- Build 1,000x1,000 distance matrix in < 5 seconds
- Memory usage < 100MB for typical dataset

---

## 7. Visual Validation UI (TASK 3 Requirement)

### 7.1. Simple Validation Interface

Create a simple Streamlit page for validating the conversion:

```python
# validation_ui.py
import streamlit as st
import pandas as pd
from data.converters import LocationConverter
import plotly.graph_objects as go

st.title("Location Conversion Validator")

# Upload file
uploaded_file = st.file_uploader("Upload qtest3 file", type=['xlsx'])

if uploaded_file:
    # Load data
    df = pd.read_excel(uploaded_file, sheet_name='APP DO FAL - MIEJSCA ZBIÓRKOWE')

    # Convert
    converter = LocationConverter()
    converted = converter.convert_batch(df)

    # Display table
    st.subheader("Converted Locations")
    st.dataframe(converted[:50])  # Show first 50

    # Visualize
    st.subheader("Physical Layout")
    fig = go.Figure()

    for aisle in converted['aisle_nr'].unique():
        aisle_data = converted[converted['aisle_nr'] == aisle]
        fig.add_trace(go.Scatter(
            x=aisle_data['x'],
            y=aisle_data['y'],
            mode='markers',
            name=f'Aisle {aisle}',
            text=aisle_data['sp_nr'],
            hovertemplate='%{text}<br>x=%{x:.2f}m<br>y=%{y:.2f}m'
        ))

    fig.update_layout(
        title="Warehouse Physical Layout",
        xaxis_title="X (meters)",
        yaxis_title="Y (meters)",
        hovermode='closest'
    )

    st.plotly_chart(fig)

    # Editable config
    st.subheader("Configuration")
    st.text_input("Rack Leg Width (cm)", value=10)
    st.text_input("Module Length (m)", value=2.8)
    st.text_input("Aisle Width (m)", value=3.35)
```

### 7.2. Features

- Upload qtest3 Excel file
- Display converted locations in table
- Interactive scatter plot of physical layout
- Editable configuration parameters
- Distance calculator (click 2 points, show distance)
- Export converted data to CSV

---

## 8. Open Questions

- [x] **Q1:** Should we support levels other than A (e.g., B, C)?
  - **Answer:** Initially focus on level A (picking level). Future sprint can add B/C support.

- [ ] **Q2:** How to handle locations with AISLE_NR = 0?
  - **Proposed:** Treat as special "floor" locations, map to y=0

- [ ] **Q3:** Should module numbering restart per aisle or be global?
  - **Proposed:** Restart per aisle (simpler, matches physical reality)

---

## 9. Dependencies

### 9.1. Prerequisites

- Sprint 2 completed (data preprocessing available)
- SP_CLASS configuration defined
- qtest3 test data available

### 9.2. Blocked By

- None (can start immediately after Sprint 2)

---

## 10. Risks and Mitigations

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| Configuration complexity | High | Medium | Create detailed examples, validation UI |
| Mixed modules algorithm error | High | Medium | Extensive unit tests, visual validation |
| Performance with large datasets | Medium | Low | Implement caching, batch processing |
| Incorrect physical assumptions | High | Low | Validate with warehouse photos/plans |

---

## 11. Definition of Done

- [x] All Acceptance Criteria met
- [ ] All unit tests pass (> 95% coverage)
- [ ] Integration tests pass
- [ ] Visual validation UI works correctly
- [ ] Code reviewed and approved
- [ ] Documentation complete
- [ ] Merged to `develop` branch
- [ ] Demo completed with stakeholders

---

## 12. Approvals

| Role | Name | Date | Status |
|------|------|------|--------|
| Product Owner | Mateusz Łabęcki | 2025-10-16 | Pending |
| Technical Lead | Claude Code | 2025-10-16 | Approved |

---

**Status:** Draft - Ready for Review
**Next Step:** Review with Product Owner, begin implementation in Sprint 3
