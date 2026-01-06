# Session Notes - Liewood Wave Optimizer

**Project**: TASK 3 - Location Conversion Validation
**Last Updated**: 2025-10-20

---

## Current Session Summary (2025-10-20)

### ✅ Code Quality Improvements

**Session Focus**: Lint error cleanup and code quality improvements

#### Completed Tasks

1. **Lint Error Cleanup** ✅
   - **Initial state**: 53 lint errors
   - **Final state**: 22 errors (only cosmetic style issues)
   - **Reduction**: 58% improvement
   - **Commit**: `c51b628` - "refactor: Fix lint errors and improve code quality"

2. **Fixed Error Types** ✅
   - **F401**: Removed 11 unused imports
   - **F841**: Fixed 13 unused variables
   - **F541**: Fixed 2 f-strings without placeholders
   - **F824**: Removed 1 unnecessary global statement
   - **E402**: Added noqa for 2 intentional late imports

3. **Files Modified** ✅
   - 15 Python files cleaned
   - All functional errors eliminated
   - Only style issues remain (line length, indentation)

4. **Documentation Updated** ✅
   - Updated `CHANGELOG.md` with 2025-10-20 entry
   - Updated `SESSION_NOTES.md` (this file)
   - Updated `README.md` with Streamlit UI quick access commands

5. **Oracle DB Integration Planning** ✅
   - Created `ORACLE_DB_SETUP_CHECKLIST.md` for Arkadiusz Sobczyk
   - Documented connection requirements, table schema mapping, import procedures
   - Ready to forward to senior developer for Oracle configuration

#### Lint Audit Setup Recommendations
- Pre-commit hooks for automatic checking
- GitHub Actions for CI/CD
- Make commands for quick checks
- VS Code integration for real-time linting

---

### 🚧 Location Exceptions Feature (In Progress)

**Session Focus**: Add blocked location handling for conversion algorithm

#### Feature Overview

**Problem**:
- Warehouse has blocked locations (hydrants, maintenance, reserved areas)
- These locations exist physically but cannot store goods
- Conversion algorithm needs to mark them as blocked during layout_main generation
- Blocked locations needed for distance matrix calculation

**Solution**:
- Add exceptions management UI to validation_ui.py
- Configure blocked locations based on physical distance from row start
- Mark locations as BLOCKED during conversion (not after)
- Locations remain in layout_main for distance matrix but flagged as unavailable

#### Implementation Plan

**Feature 1: Configurable Row Range** ✅
- Add pickable row range to configuration
- Liewood WW1: Rows 3-22 (pickable area)
- Config file: `config/warehouse_config.yaml` or add to `constraints.yaml`

**Feature 2: Location Exceptions Management** 🚧
- Exception types: hydrant, maintenance, reserved, damaged
- Input method: Distance-based (e.g., "at 180cm from row start")
- Storage: `config/location_exceptions.yaml`
- UI: New tab in validation_ui.py for CRUD operations

#### Backup Created ✅

**Restore Point**: `validation_ui.py.backup` (commit `dd1a3c3`)
- Created before adding exceptions feature
- Restore command: `cp validation_ui.py.backup validation_ui.py`

#### Exception Configuration Format

```yaml
# config/location_exceptions.yaml

warehouse_config:
  ww1:
    pickable_rows:
      start: 3
      end: 22

location_exceptions:
  # Distance-based exceptions (from row start)
  - row: 3
    distance_cm: 180
    exception_type: "hydrant"
    reason: "Fire safety equipment"
    width_cm: 45

  - row: 3
    distance_cm: 520
    exception_type: "maintenance"
    reason: "Damaged shelving"
    width_cm: 45
```

#### Testing Plan (Tomorrow)

**Row 3 Physical Validation**:
1. Walk through warehouse Row 3
2. Identify actual blocked locations (hydrants, etc.)
3. Measure distance from row start to each blocked location
4. Add exceptions to config file
5. Run conversion and validate blocked locations appear correctly
6. Verify distance matrix calculation includes blocked locations

#### Files Modified

1. ✅ `validation_ui.py.backup` - Backup created
2. 🔜 `config/location_exceptions.yaml` - NEW (exception definitions)
3. 🔜 `config/warehouse_config.yaml` - NEW (row range config) or add to existing
4. 🔜 `data/converters.py` - Load and apply exceptions during conversion
5. 🔜 `validation_ui.py` - Add exceptions management tab

#### Next Session Tasks

**Tomorrow**:
- [ ] Walk through warehouse Row 3
- [ ] Document blocked locations with distances
- [ ] Test exceptions UI
- [ ] Validate conversion with blocked locations
- [ ] Verify distance matrix generation

**Commands**:
```bash
# Run validation UI with exceptions tab
streamlit run validation_ui.py --server.port=8502

# Test conversion with Row 3 + exceptions
python3 show_row3_modules.py
```

---

## Previous Session Summary (2025-10-17)

### ✅ Completed Tasks

1. **Row 3 Validation - PASSED** ✅
   - Validated 166 A0 locations across 28 modules
   - Cardboard pairing: 12 pairs (MOD1-MOD4)
   - Half-pallet pairing: 71 pairs (MOD5-MOD28)
   - All unit tests passing (17/17)
   - Algorithm confirmed working correctly

2. **Fixed UI Bug** ✅
   - Issue: CSV exports were missing modules (only showing 4 instead of 28)
   - Root cause: Default SP_CLASS filter excluding half-pallets
   - Fix: Removed default filter in `validation_ui.py:134`
   - Status: Export now includes all location types

3. **Documentation Complete** ✅
   - Created `VALIDATION_STATUS.md` - Validation report
   - Created `ALGORITHM_MAPPING.md` - Technical documentation
   - Created `WAREHOUSE_VALIDATION_CHECKLIST.md` - Physical validation guide
   - Updated configuration files with comments

### 🎯 Current Status

**Row 3**: ✅ **PERFECT** - Ready for warehouse physical validation

---

## 📋 NEXT SESSION - EXCEPTIONS FEATURE

### User Request
> "row 3 is perfect but in the next session we will add exceptions feature"

### Feature Requirements (To Be Defined)

**Exceptions Feature** - Location-specific overrides for special cases

#### Potential Use Cases:
1. **Manual Module Overrides**
   - Force specific locations to specific modules
   - Override automatic assignment for special cases

2. **Location Exclusions**
   - Mark locations as temporarily unavailable
   - Exclude damaged/maintenance locations from route planning

3. **Custom Pairing Rules**
   - Override default even+odd pairing for specific locations
   - Handle non-standard location configurations

4. **Width Overrides**
   - Custom width for oversized items
   - Adjust module capacity for specific locations

#### Questions to Clarify Next Session:

1. **What type of exceptions are needed?**
   - Module assignment overrides?
   - Location exclusions?
   - Custom pairing rules?
   - Width/capacity adjustments?
   - Other special cases?

2. **Where should exceptions be configured?**
   - New YAML file (e.g., `config/location_exceptions.yaml`)?
   - Database table?
   - Excel file for easy editing?
   - UI interface?

3. **Exception format example?**
   ```yaml
   exceptions:
     - location: "WW1-03-A0-042"
       type: "module_override"
       module_nr: 10
       reason: "Special oversized items"

     - location: "WW1-17-A0-*"
       type: "exclude"
       reason: "Row 17 maintenance in progress"

     - locations: ["WW1-05-A0-100", "WW1-05-A0-101"]
       type: "custom_pair"
       pair_id: "100+101"
       width_cm: 100
       reason: "Non-standard pallet configuration"
   ```

4. **How should exceptions interact with algorithm?**
   - Apply before module assignment?
   - Apply after and override results?
   - Validate exceptions (prevent conflicts)?

5. **UI for exceptions management?**
   - Add to validation_ui.py?
   - Separate exceptions management UI?
   - Just file-based configuration?

#### Proposed Implementation Plan:

**Phase 1: Configuration**
- Create `config/location_exceptions.yaml`
- Define exception schema
- Add validation for exception rules

**Phase 2: Algorithm Integration**
- Load exceptions in `LocationConverter.__init__()`
- Apply exceptions during conversion
- Log exceptions applied
- Handle conflicts/validation

**Phase 3: UI Integration**
- Add exceptions tab to `validation_ui.py`
- Upload/edit exceptions file
- Preview exceptions impact
- Export results with exceptions highlighted

**Phase 4: Testing**
- Unit tests for exception handling
- Test edge cases (conflicting exceptions)
- Validate with production data

#### Files to Modify:

1. **`config/location_exceptions.yaml`** (NEW)
   - Exception definitions

2. **`data/converters.py`**
   - Add exception loading
   - Add exception application logic
   - Add logging for applied exceptions

3. **`validation_ui.py`**
   - Add exceptions upload/management
   - Display exceptions in results
   - Highlight overridden locations

4. **`tests/test_converters.py`**
   - Add exception test cases

5. **`ALGORITHM_MAPPING.md`**
   - Document exceptions feature

---

## 📝 Technical Context for Next Session

### Current Algorithm Flow (Before Exceptions)

```
Input Data
  ↓
Warehouse Filtering (row_range)
  ↓
Level Filtering (A, A0-A4)
  ↓
Parse Location IDs
  ↓
Ground Level Processing (A0, A)
  ├─ Detect Pairable
  ├─ Create Pairs
  ├─ Assign Modules
  └─ Calculate Coordinates
  ↓
Vertical Inheritance (A1-A4)
  ↓
Output with LAYOUT_MAIN
```

### Proposed Flow (With Exceptions)

```
Input Data
  ↓
Load Exceptions (exceptions.yaml)
  ↓
Warehouse Filtering
  ↓
Apply Exclusion Exceptions ← NEW
  ↓
Level Filtering
  ↓
Parse Location IDs
  ↓
Apply Module Override Exceptions ← NEW
  ↓
Ground Level Processing
  ├─ Apply Custom Pairing Exceptions ← NEW
  ├─ Apply Width Override Exceptions ← NEW
  ├─ Detect Pairable
  ├─ Create Pairs
  ├─ Assign Modules
  └─ Calculate Coordinates
  ↓
Vertical Inheritance
  ↓
Apply Final Overrides ← NEW
  ↓
Output with LAYOUT_MAIN + Exception Flags
```

---

## 🔧 Current System State

### Configuration Files
- ✅ `config/sp_class_config.yaml` - Working perfectly
- ✅ `config/constraints.yaml` - Warehouse constraints
- 🆕 `config/location_exceptions.yaml` - TO BE CREATED

### Code Files Status
- ✅ `data/converters.py` - Working, ready for exceptions integration
- ✅ `validation_ui.py` - Working, ready for exceptions tab
- ✅ `tests/test_converters.py` - 17/17 passing, ready for new tests

### Validation Status
- ✅ Row 3: Perfect (166 A0 → 28 modules)
- 🔜 Row 20, 27, 28: To be validated
- 🔜 Full warehouse (rows 1-24): After exceptions feature

---

## 💡 Additional Notes

### Known Working Features
- ✅ Pairing logic (cardboard + half-pallets)
- ✅ Module assignment (260cm capacity)
- ✅ Vertical stacking inheritance
- ✅ Warehouse filtering
- ✅ Level filtering
- ✅ Export to CSV
- ✅ UI validation interface

### Known Limitations (By Design)
- Missing location gaps (006-009, 016-019, etc.) - Confirmed physical gaps
- High rack levels (B+) filtered out - Not used in picking
- Row range filtering - Warehouse-specific

### Potential Future Enhancements
- Real-time Oracle sync
- 3D coordinate system (with Z-axis)
- Dynamic module capacity per row
- Performance optimization for full warehouse
- Exception conflict detection
- Exception expiry dates (temporary exclusions)

---

## 📞 Questions to Ask User Next Session

1. **Exception Use Cases**
   - What specific exceptions do you need?
   - Can you provide real examples from warehouse?

2. **Exception Management**
   - Who will manage exceptions? (Operations team? IT?)
   - How often will exceptions change?
   - Need approval workflow?

3. **Exception Priority**
   - What happens if exceptions conflict?
   - Which rules take precedence?

4. **Integration with WMS**
   - Should exceptions sync with WMS?
   - Export exceptions to Oracle database?

5. **Validation Requirements**
   - Test rows for exceptions: 20, 27, 28?
   - Any specific edge cases to handle?

---

## 🎯 Success Criteria for Next Session

### Minimum Viable Product (MVP)
- [ ] Define exception schema
- [ ] Create `config/location_exceptions.yaml`
- [ ] Implement basic exception loading
- [ ] Apply exceptions in conversion algorithm
- [ ] Add unit tests for exceptions
- [ ] Update documentation

### Stretch Goals
- [ ] UI for exception management
- [ ] Exception validation/conflict detection
- [ ] Export exceptions with results
- [ ] Validate rows 20, 27, 28 with exceptions

---

## 📚 Documentation Status

### Completed Documentation
- ✅ `README.md` - Project overview
- ✅ `VALIDATION_STATUS.md` - Validation report
- ✅ `ALGORITHM_MAPPING.md` - Technical documentation
- ✅ `WAREHOUSE_VALIDATION_CHECKLIST.md` - Physical validation guide
- ✅ `SESSION_NOTES.md` - This file

### To Be Updated Next Session
- 🔄 `ALGORITHM_MAPPING.md` - Add exceptions section
- 🔄 `VALIDATION_STATUS.md` - Update with exceptions results
- 🆕 `EXCEPTIONS_GUIDE.md` - User guide for exceptions feature (optional)

---

## 🚀 Quick Start for Next Session

### Resume Work Commands

```bash
# Navigate to project
cd /home/mateusz-labecki/programowanie/picker_optimization/liewood_wave_optimizer

# Check current status
git status

# Run validation UI (if needed)
streamlit run validation_ui.py --server.port=8502

# Run tests
pytest tests/test_converters.py -v

# View Row 3 results
python3 show_row3_modules.py
```

### Files to Review
1. `SESSION_NOTES.md` - This file (start here!)
2. `VALIDATION_STATUS.md` - Current validation status
3. `ALGORITHM_MAPPING.md` - Algorithm details
4. `data/converters.py` - Main converter class

---

**Session Status**: ✅ Row 3 validation complete, ready for exceptions feature
**Next Focus**: Implement location exceptions system
**Priority**: Define exception requirements and schema

---

**Document Version**: 1.0
**Created**: 2025-10-17
**Purpose**: Continuation guide for next session

---

## Current Session Summary (2025-10-21)

### ✅ Validation UI Enhancements

**Session Focus**: Warehouse setup configuration and location exceptions improvements

#### Completed Tasks

1. **Aisle Distances Auto-Loading** ✅
   - Added function to load aisle distances from Excel file
   - Source: `specifications/main/dist_matrix_point_zero_to_aisles.xlsx`
   - Auto-populates Point_0 to Aisle Entry distances in Warehouse Setup tab
   - Converts from cm to meters automatically
   - Pre-fills aisles 1-10 with actual measurements

2. **Aisle Distance Cleanup on Save** ✅
   - Added validation to remove invalid aisle entries when saving config
   - Only keeps aisles within current row range (e.g., rows 3-22 → aisles 2-11)
   - Prevents orphaned aisle data in config file
   - Shows confirmation message with saved aisle range

3. **Sidebar Row Range Dynamic Loading** ✅
   - Sidebar now reads row_min/row_max from `warehouse_setup.yaml` first
   - Falls back to `sp_class_config.yaml` if warehouse_setup doesn't exist
   - Updates automatically when warehouse setup is saved
   - No more hardcoded row ranges

4. **Location Exceptions Simplified** ✅
   - Reduced to 2 exception types: `hydrant` and `blocked`
   - Removed `status` field (permanent/temporary)
   - Removed `reason` free text field
   - Simplified form: Location ID + Exception Type only
   - Added conflict detection: prevents same location with different types

5. **Exception Validation Logic** ✅
   - One exception per location rule enforced
   - Duplicate detection with same type → error
   - Conflict detection with different type → error with clear message
   - Must delete existing exception before changing type
   - Format validation for location IDs

6. **Documentation Updates** ✅
   - Updated `EXCEPTIONS_QUICK_START.md` with new simplified workflow
   - Added conflict detection rules and examples
   - Updated CSV format examples
   - Simplified UI reference guide
   - Updated in-app documentation (validation_ui.py)

#### Technical Details

**File**: `validation_ui.py`

**Key Changes**:
- Lines 522-552: `load_default_aisle_distances()` function
- Lines 594-615: Aisle cleanup logic on save
- Lines 115-142: Dynamic sidebar row range from YAML
- Lines 954-1029: Simplified exception form (2 fields only)
- Lines 1002-1014: Conflict detection logic
- Lines 1020: Simplified table columns (3 columns)
- Lines 1156-1196: Updated documentation

**Config Structure**:
```yaml
location_exceptions:
- location_id: WW1-03-A0-042
  exception_type: hydrant
  added_date: '2025-10-21'
- location_id: WW1-17-A-100
  exception_type: blocked
  added_date: '2025-10-21'
```

#### Validation Rules

**Location Exception Rules**:
1. One exception per location (no duplicates)
2. No conflicting types (cannot be both hydrant and blocked)
3. Valid location ID format: `WW\d+-\d+-[A-Z]\d*-\d+`
4. To change type: delete existing → add new

**Aisle Distance Rules**:
1. Auto-loads from Excel on first run
2. Only aisles within row range are saved
3. Cleanup happens automatically on save
4. Invalid aisles removed transparently

#### Benefits

**User Experience**:
- ✅ Simpler exception management (2 types vs 4)
- ✅ Fewer fields to fill (2 vs 5)
- ✅ Clear conflict messages
- ✅ Auto-cleanup of invalid data
- ✅ Dynamic row range updates

**Data Quality**:
- ✅ No orphaned aisle entries
- ✅ No conflicting exceptions
- ✅ Valid location IDs only
- ✅ Consistent exception types

**Maintenance**:
- ✅ Less complex validation logic
- ✅ Clearer error messages
- ✅ Easier to debug
- ✅ Better documentation

#### Next Steps

**Conversion Integration** (Pending):
- [ ] Load exceptions from YAML in LocationConverter
- [ ] Mark locations with BLOCKED_HYDRANT or BLOCKED status
- [ ] Include blocked locations in distance matrix
- [ ] Prevent wave optimizer from using blocked locations

**Testing** (Tomorrow):
- [ ] Warehouse walkthrough with validation UI
- [ ] Add actual hydrant/blocked locations
- [ ] Verify row range 3-22
- [ ] Test aisle distances (aisles 2-11)
- [ ] Export results for review

---

## Current Session Summary (2025-10-23)

### ✅ CRITICAL FIX: Location Pairing Logic Correction

**Session Focus**: Fix incorrect pairing logic for half-pallets (POLOWKOWE)

#### Problem Discovered

**Initial Error**: Half-pallets were being treated as paired locations, causing:
1. All POLOWKA locations showing PAIR_ID like "040+041" (incorrect)
2. Multiple operations mapping to same layout_main location (66 POLOWKA → 1 layout_main)
3. Algorithm grouped by PAIR_ID, treating all PAIR_ID="-" as one giant group

**User Feedback**: "POLOWKA no pairs i said no pairs" → "file for row 4 is wrong even more than ever"

#### Root Cause Analysis

**converters.py:370** - `_is_cardboard_location()` function:
```python
# BROKEN CODE:
return is_a0_level and (is_cardboard_class or is_halfpallet_class)
```
This returned True for both KARTONOWE and POLOWKOWE, causing POLOWKA to be paired.

**converters.py:854-932** - Mapping algorithm grouped by PAIR_ID first:
```python
# BROKEN LOGIC:
for pair_id in sorted(row_data['PAIR_ID'].dropna().unique()):
    pair_locs = row_data[row_data['PAIR_ID'] == pair_id]
    # Map entire group to ONE layout_main
```
All non-paired locations had PAIR_ID="-", so they became one giant group.

#### Solution Implemented

**Fix 1: Pairing Detection** (`converters.py:370`)
```python
def _is_cardboard_location(sp_nr: str, sp_class: str) -> bool:
    """Check if location requires pairing (A0 level + cardboard class ONLY).

    IMPORTANT: Only KARTONOWE (cardboard) requires pairing!
    - KARTONOWE: YES pairing (000+001, 002+003, etc.)
    - POLOWKOWE: NO pairing (individual 80cm locations)
    - PALETY: NO pairing (individual 80cm locations)
    - POSADZKA: NO pairing (individual 80cm locations)
    """
    is_a0_level = '-A0-' in sp_nr
    is_cardboard_class = 'KARTONOWE' in sp_class.upper()
    # IMPORTANT: Only cardboard requires pairing, NOT half-pallets!
    return is_a0_level and is_cardboard_class
```

**Fix 2: Mapping Algorithm Rewrite** (`converters.py:854-932`)
- Changed from grouping by PAIR_ID to processing in physical order (PLACE_NR)
- Process each location individually and check if it's paired or non-paired
- **Paired (KARTON)**: Find all members of pair, map all to ONE layout_main
- **Non-paired (POLOWKA/PALETA/POSADZKA)**: Map EACH to its own layout_main
- Track used layout_main to prevent duplicate assignments

Key algorithm change:
```python
# Process locations in physical order (by PLACE_NR)
row_data = row_data.sort_values('PLACE_NR')

for idx, loc in row_data.iterrows():
    pair_id = loc['PAIR_ID']

    # Check if this is a paired location (KARTON with real pair ID like "000+001")
    if pair_id and pair_id != '-' and '+' in pair_id:
        # PAIRED: Map entire pair to ONE layout_main
        pair_locs = row_data[row_data['PAIR_ID'] == pair_id]
        # ... assign all to same layout_main
    else:
        # NON-PAIRED: Map individually to its own layout_main
        # ... assign to unique layout_main
```

#### Configuration Updates

**sp_class_config.yaml** - Complete specification rewrite:

1. **LIE ZBIORKA PALETY**:
   - `pairing: false`, `stacking: false`
   - `width_cm: 80`, `height_cm: 195`
   - `levels_allowed: ["A", "B", "C", "D", "E"]`

2. **LIE ZBIORKA POLOWKOWE** (CRITICAL CORRECTION):
   - `pairing: false` ← Changed from true!
   - `stacking: false`
   - `width_cm: 80` ← NOT 40cm! Same as full pallet
   - `levels_allowed: ["A", "B", "C", "D", "E"]`
   - Comment: "IMPORTANT: Same as full pallet, NOT 40cm!"

3. **LIE ZBIORKA REGALY KARTONOWE**:
   - `pairing: true` ← ONLY this type requires pairing!
   - `stacking: true`
   - `width_cm: 45`, `width_cm_pair: 80`
   - `stacking_levels: 5` (A0-A4 typical)
   - `levels_allowed: ["A0", "A1", "A2", "A3", "A4", "B0", "B1", "B2", "B3", "B4", ...]`

4. **LIE POSADZKA**:
   - `pairing: false`, `stacking: false`
   - `width_cm: 80`, `height_cm: 195`
   - `levels_allowed: ["A", "B", "C", "D", "E"]`

#### Documentation Updates

**ALGORITHM_MAPPING.md** - Major corrections:

1. **Pairing Logic Section**:
   - Title changed to: "CRITICAL: Only Cardboard Requires Pairing!"
   - Clear specification for each location type
   - POLOWKA: "NO PAIRING - Physical Reality: Individual 80cm locations"
   - Emphasized width: 80cm (NOT 40cm!)

2. **Example 2 Rewritten**:
   - Changed from showing POLOWKA as paired (2:1)
   - Now shows POLOWKA as individual 1:1 mapping
   - Row 4 example with 66 POLOWKA → 66 unique layout_main

3. **Configuration Examples**:
   - Updated with correct pairing/stacking flags
   - Added height_cm, levels_allowed specifications
   - Clear comments for all location types

#### Verification Results

**Row 4 (Ground Level A0 only)**:
- Total: 82 layout_main locations
- Blocked: 5 (places 41-42, 44-46)
- Available: 77
- Occupied: 77 (100% utilization)

**KARTON (Paired) - Correct**:
- 28 KARTON locations → 14 pairs
- Each pair maps to ONE layout_main (2:1 ratio)
- Examples:
  - `000+001` → WW1-04-A-001 ✓
  - `002+003` → WW1-04-A-002 ✓
  - `132+133` → WW1-04-A-072 ✓

**POLOWKA (Non-paired) - FIXED**:
- 66 POLOWKA locations → 66 unique layout_main (1:1 ratio)
- All show PAIR_ID="-" ✓
- Each maps to its own layout_main ✓
- Examples:
  - WW1-04-A0-040 → WW1-04-A-013
  - WW1-04-A0-041 → WW1-04-A-014
  - WW1-04-A0-042 → WW1-04-A-015

**Row 14 & 15**: Same pattern, all correct ✓

**Blocking Logic**: Working correctly, all operations skip blocked locations ✓

#### Files Modified

**Commit**: `1104416` - "fix: Correct location pairing logic - only cardboard requires pairing"

1. **data/converters.py** (475 lines changed):
   - Fixed `_is_cardboard_location()` (line 370)
   - Complete mapping algorithm rewrite (lines 854-932)
   - Added layout_main reference loading
   - Added blocking by (warehouse, row, place) tuple

2. **config/sp_class_config.yaml**:
   - LIE ZBIORKA PALETY: Added pairing=false, stacking=false, levels_allowed
   - LIE ZBIORKA POLOWKOWE: Changed pairing to false, width to 80cm
   - LIE ZBIORKA REGALY KARTONOWE: Enhanced with stacking specs
   - LIE POSADZKA: Added full specifications

3. **ALGORITHM_MAPPING.md**:
   - Updated pairing logic section with CRITICAL warning
   - Rewrote Example 2 (POLOWKA 1:1 mapping)
   - Updated configuration examples
   - Corrected vertical level notation
   - Fixed module capacity notes

#### Key Learnings

**Physical Warehouse Reality**:
- KARTONOWE: 2 cardboard stacks on 1 pallet base (45cm each) → 80cm pair
- POLOWKOWE: Individual 80cm locations (NOT 40cm, NOT paired!)
- PALETY: Individual 80cm europallets
- POSADZKA: Individual 80cm floor positions

**Algorithm Design Principle**:
- Process locations in physical order (PLACE_NR), not logical groups (PAIR_ID)
- Check each location individually for pairing status
- Track used layout_main to ensure proper 1:1 or 2:1 mapping

**Configuration Clarity**:
- Explicit pairing/stacking flags prevent ambiguity
- Width specifications must match physical reality
- Levels_allowed prevents data errors

#### Testing & Validation

**Test Command**:
```bash
python scripts/verify_layout_main_coverage.py 2>/dev/null
```

**Test Rows**: 4, 14, 15 (A0 and A levels only for fast verification)

**Success Criteria** (All Met ✓):
- KARTON pairs correctly (2:1 mapping)
- POLOWKA individual (1:1 mapping)
- Blocked locations excluded from assignment
- No empty available layout_main
- All operations have valid layout_main assignment

**User Confirmation**:
> "row 4 seems perfect row 14 and 15 too"

#### Next Steps

**Production Testing** (Pending User):
- [ ] Upload fresh "miejsca zbiorkowe" data from warehouse
- [ ] Verify mapping with real production data
- [ ] Test with all levels (not just A0/A)
- [ ] Validate blocking logic with actual blocked locations

**Future Enhancements**:
- [ ] Add more verification scripts for other rows
- [ ] Performance testing with full warehouse data
- [ ] Integration with wave optimizer for route planning

#### Technical Metrics

**Before Fix**:
- 66 POLOWKA → 1 layout_main (wrong!)
- Multiple operations colliding on same location
- PAIR_ID showing incorrect pairs for non-paired types

**After Fix**:
- 66 POLOWKA → 66 unique layout_main (correct!)
- Each location maps to appropriate layout_main
- PAIR_ID="-" for all non-paired types
- 1:1 mapping for POLOWKA/PALETA/POSADZKA
- 2:1 mapping for KARTON only

**Code Changes**:
- 3 files modified
- 475 lines changed in converters.py
- Complete algorithm rewrite (78 lines)
- Configuration expanded from 55 to 112 lines

---