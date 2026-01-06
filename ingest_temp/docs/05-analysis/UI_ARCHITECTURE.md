# UI Architecture - Admin vs User Interface

**Created**: 2025-12-07
**Status**: Documentation Complete, User UI Awaiting Specification
**Related Features**: FEAT-010 (Admin UI), FEAT-019 (User UI)

---

## Executive Summary

The picker optimization system has **two separate Streamlit applications** serving different user personas:

1. **Admin UI** (`app/admin_ui.py`) - STABLE - Full administrative interface for IT staff
2. **User UI** (`app/user_ui.py`) - DESIGN - Simplified interface for shift managers (awaiting specification)

Both UIs share the same **business logic layer** (WavePlanningService) but present different interfaces tailored to their users' needs.

---

## Architectural Principles

### 1. Separation of Concerns
- **Presentation Layer**: Two separate Streamlit apps (admin_ui.py, user_ui.py)
- **Business Logic Layer**: Shared WavePlanningService (wave_planning/wave_planning.py)
- **Data Layer**: Shared models, converters, and optimization algorithms

### 2. Service Layer Pattern
```
┌─────────────────┐         ┌─────────────────┐
│   Admin UI      │         │    User UI      │
│  (8 tabs)       │         │  (3 steps)      │
│  Port 8501      │         │  Port 8502      │
└────────┬────────┘         └────────┬────────┘
         │                           │
         └───────────┬───────────────┘
                     │
         ┌───────────▼────────────┐
         │ WavePlanningService    │
         │  (Business Logic)      │
         └───────────┬────────────┘
                     │
         ┌───────────▼────────────┐
         │  Data & Optimization   │
         │  - DistanceMatrix      │
         │  - LocationConverter   │
         │  - V2m Algorithm       │
         │  - ILS Algorithm       │
         └────────────────────────┘
```

### 3. No Code Duplication
- Wave planning logic exists ONCE in WavePlanningService
- Both UIs call the same service methods
- Configuration is centralized in YAML files
- Algorithms are shared (V2m, ILS)

---

## Admin UI (FEAT-010)

**Status**: ✅ STABLE
**File**: `app/admin_ui.py` (1,029 lines)
**Port**: 8501
**Last Modified**: 2025-11-28
**User Persona**: IT staff, warehouse administrators

### Capabilities

**8 Tabs with Full Features**:

1. **Planowanie Fal** (Wave Planning)
   - Upload 3 files (shipments, stock, structures)
   - **Algorithm selection** (V2m, ILS, distance-aware, etc.)
   - **Full configuration** (constraints, parameters)
   - Generate waves
   - Download results
   - View detailed statistics

2. **Macierz Odległości** (Distance Matrix)
   - Build/rebuild distance matrix
   - View matrix statistics
   - Export matrix to CSV
   - Diagnostics and validation

3. **Layout Magazynu** (Warehouse Layout)
   - Visualize warehouse structure
   - View blocked locations
   - Inspect corridors and aisles

4. **Wyjątki Lokalizacji** (Location Exceptions)
   - View unmapped locations
   - See graceful degradation handling
   - Diagnostics for overflow locations

5. **Konfiguracja** (Configuration)
   - Edit optimization parameters
   - Update warehouse setup
   - Configure algorithm constraints

6. **Benchmarking**
   - Compare algorithm performance
   - Run performance tests
   - Generate benchmark reports

7. **Testy Algorytmów** (Algorithm Tests)
   - Test individual algorithms
   - Validate optimization results
   - Debug wave generation

8. **Diagnostyka** (Diagnostics)
   - System health checks
   - Data validation
   - Error logs and debugging

### Technical Architecture (Modular)

```
app/
├── admin_ui.py (1,029 lines - main app)
└── ui/
    ├── tabs/
    │   ├── distance_matrix_tab.py (36KB)
    │   ├── wave_planning_tab.py (66KB)
    │   ├── warehouse_layout_tab.py (20KB)
    │   └── location_exceptions_tab.py (14KB)
    └── components/
        ├── file_upload.py
        └── results_display.py
```

**Benefits of Modular Structure**:
- Each tab is a separate file (maintainability)
- Reusable components extracted
- Easy to add/remove tabs
- Clear separation of concerns

### Launch Command

```bash
conda activate picker_optimization
streamlit run app/admin_ui.py --server.port 8501
```

Access: http://localhost:8501

---

## User UI (FEAT-019)

**Status**: 📋 DESIGN (Awaiting User Specification)
**File**: `app/user_ui.py` (will replace 403-line outdated stub)
**Port**: 8502
**User Persona**: Shift managers (kierownicy zmiany)

### Capabilities (Planned)

**3-Step Simplified Workflow**:

1. **Upload Files**
   - Drag & drop shipments file (.xlsx)
   - Drag & drop stock file (.xlsx)
   - Drag & drop structures file (.xlsx)

2. **Generate Wave**
   - Single button: **"🚀 GENERUJ FALĘ"**
   - No configuration options (pre-configured by admin)
   - No algorithm selection (admin pre-selects best)

3. **Download Results**
   - View generated waves (table)
   - See basic statistics (count, distance, volume)
   - Download waves (Excel/CSV)

### UI Mockup

```
┌────────────────────────────────────────────┐
│ 📦 Planowanie Fal - Kierownik Zmiany      │
├────────────────────────────────────────────┤
│                                            │
│ 1️⃣ Wgraj Pliki:                            │
│   [📄 Wysyłki (.xlsx)]                     │
│   [📦 Stan Magazynu (.xlsx)]               │
│   [📊 Struktury (.xlsx)]                   │
│                                            │
│ 2️⃣ Generuj Falę:                           │
│   ┌──────────────────────────────────┐    │
│   │   🚀 GENERUJ FALĘ                │    │
│   └──────────────────────────────────┘    │
│                                            │
│ 3️⃣ Wyniki:                                 │
│   📊 Wygenerowano: 15 fal                 │
│   📏 Średnia odległość: 125.5m            │
│   📦 Łącznie: 450 przesyłek               │
│                                            │
│   [⬇️ Pobierz Fale (Excel)]               │
│                                            │
└────────────────────────────────────────────┘
```

### Technical Approach (Planned)

```python
# app/user_ui.py (simplified Streamlit app)

import streamlit as st
from liewood_wave_optimizer.wave_planning import WavePlanningService

st.title("📦 Planowanie Fal - Kierownik Zmiany")

# Step 1: Upload files
shipments = st.file_uploader("Wysyłki", type=["xlsx"])
stock = st.file_uploader("Stan Magazynu", type=["xlsx"])
structures = st.file_uploader("Struktury", type=["xlsx"])

# Step 2: Generate button
if st.button("🚀 GENERUJ FALĘ", type="primary"):
    if all([shipments, stock, structures]):
        # Initialize service with PRE-CONFIGURED settings
        service = WavePlanningService(
            algorithm="distance_aware_range",  # V2m (admin-selected)
            config_path="config/optimization_config.json"
        )

        # Load data
        shipments_df = pd.read_excel(shipments, skiprows=4)
        stock_df = pd.read_excel(stock, skiprows=4)
        structures_df = pd.read_excel(structures, skiprows=4)

        # Generate waves (pre-configured parameters)
        waves = service.create_waves(
            orders_df=shipments_df,
            stock_df=stock_df,
            separate_single_multi=True,      # Pre-configured
            separate_by_ship_date=True,      # Pre-configured
            keep_orders_together=True,       # Pre-configured
        )

        # Display results
        st.success(f"✅ Wygenerowano {len(waves)} fal")
        st.dataframe(waves)

        # Offer download
        st.download_button(
            label="⬇️ Pobierz Fale (Excel)",
            data=waves.to_excel(),
            file_name="fale.xlsx"
        )
    else:
        st.error("Wgraj wszystkie 3 pliki!")
```

### Launch Command (Planned)

```bash
conda activate picker_optimization
streamlit run app/user_ui.py --server.port 8502
```

Access: http://localhost:8502

---

## Comparison: Admin UI vs User UI

| Feature | Admin UI | User UI |
|---------|----------|---------|
| **User Persona** | IT staff, admins | Shift managers |
| **Usage Frequency** | As needed | 3× daily (per shift) |
| **Complexity** | Full-featured | Simplified |
| **Tabs/Steps** | 8 tabs | 3 steps |
| **Lines of Code** | 1,029 lines | ~200 lines (planned) |
| **Port** | 8501 | 8502 |
| **Algorithm Selection** | ✅ Yes (dropdown) | ❌ No (pre-configured) |
| **Configuration** | ✅ Yes (edit YAML) | ❌ No (admin-only) |
| **Diagnostics** | ✅ Yes (full diagnostics) | ❌ No |
| **Benchmarking** | ✅ Yes | ❌ No |
| **Wave Generation** | ✅ Yes (with options) | ✅ Yes (one-click) |
| **File Upload** | ✅ Yes | ✅ Yes |
| **Download Results** | ✅ Yes (multiple formats) | ✅ Yes (Excel only) |
| **View Statistics** | ✅ Yes (detailed) | ✅ Yes (basic) |
| **Distance Matrix** | ✅ View/build/export | ❌ No access |
| **Warehouse Layout** | ✅ Visualize/inspect | ❌ No access |
| **Location Exceptions** | ✅ View/diagnose | ❌ No access |

---

## Shared Business Logic

Both UIs use the **same WavePlanningService** to ensure consistency.

### WavePlanningService (FEAT-013)

**File**: `src/liewood_wave_optimizer/wave_planning/wave_planning.py`
**Status**: ✅ STABLE

**Key Methods Used by Both UIs**:

```python
class WavePlanningService:
    def __init__(self, algorithm: str, config_path: str):
        """Initialize with algorithm selection and config"""

    def create_waves(
        self,
        orders_df: pd.DataFrame,
        stock_df: pd.DataFrame,
        separate_single_multi: bool = True,
        separate_by_ship_date: bool = True,
        keep_orders_together: bool = True,
    ) -> pd.DataFrame:
        """Generate waves from orders and stock data"""

    def get_wave_statistics(self, waves_df: pd.DataFrame) -> dict:
        """Calculate statistics for generated waves"""

    def export_waves(
        self,
        waves_df: pd.DataFrame,
        format: str = "excel"
    ) -> bytes:
        """Export waves to specified format"""
```

**How Admin UI Uses It**:
```python
# User selects algorithm from dropdown
algorithm = st.selectbox("Algorithm", ["V2m", "ILS", "distance_aware"])

# User configures parameters via UI
separate_single = st.checkbox("Separate single/multi", value=True)
separate_date = st.checkbox("Separate by date", value=True)

# Create service with user selections
service = WavePlanningService(algorithm=algorithm, config_path="...")
waves = service.create_waves(orders, stock, separate_single, separate_date)
```

**How User UI Uses It** (planned):
```python
# Algorithm is HARD-CODED (admin pre-selected)
algorithm = "distance_aware_range"  # V2m

# Parameters are HARD-CODED (admin pre-configured)
service = WavePlanningService(algorithm=algorithm, config_path="...")
waves = service.create_waves(
    orders,
    stock,
    separate_single_multi=True,   # FIXED
    separate_by_ship_date=True,   # FIXED
    keep_orders_together=True,    # FIXED
)
```

**Result**: Same wave generation logic, different presentation.

---

## Pre-Configured Settings for User UI

The User UI will have **no configuration options**. All settings are pre-configured by admins.

### Configuration Source

**File**: `config/optimization_config.json`

**Settings Pre-Configured by Admin**:

```yaml
# User UI Configuration (read-only for shift managers)
user_ui:
  algorithm: "distance_aware_range"  # V2m

  constraints:
    max_wave_size: 50
    max_distance: 300.0
    max_volume: 1000.0

  separation_rules:
    separate_single_multi: true
    separate_by_ship_date: true
    keep_orders_together: true

  export:
    format: "excel"
    filename_template: "fale_{date}_{shift}.xlsx"
```

**User UI reads this config** but doesn't allow editing.

**Admin UI allows editing** and saving changes.

---

## Port Allocation Strategy

**Why Separate Ports?**

1. **Security**: Different access control for admins vs users
2. **Isolation**: Admin diagnostics won't interfere with production wave generation
3. **Performance**: Heavy admin operations (benchmarking) won't slow user experience
4. **Deployment**: Can deploy on different servers or containers

**Port Assignment**:
```
Port 8501: Admin UI (full features, restricted access)
Port 8502: User UI (simplified, production use)
```

**Access Control** (planned):
```bash
# Admin UI: Restricted network access
firewall-cmd --zone=admin --add-port=8501/tcp

# User UI: Production network access
firewall-cmd --zone=production --add-port=8502/tcp
```

---

## Implementation Status

### Admin UI (FEAT-010): ✅ STABLE

**Completed**:
- ✅ All 8 tabs implemented
- ✅ Modular architecture (extracted tabs)
- ✅ Full feature set complete
- ✅ Tested and validated
- ✅ Documentation complete
- ✅ Running on port 8501
- ✅ Ready for production use

**Last Modified**: 2025-11-28 (CARDINAL_NR preservation)

**No changes planned** - feature is complete and stable.

### User UI (FEAT-019): 📋 DESIGN

**Current Status**:
- ❌ Existing `app/user_ui.py` is **OUTDATED** (Oct 31, 403 lines)
- ❌ Stub code, not aligned with specification
- ✅ Architecture designed and documented
- 📋 **AWAITING USER SPECIFICATION from shift managers**

**Before Implementation**:
- [ ] **User to gather requirements from shift managers** (priority task)
- [ ] Validate UI mockup with actual users
- [ ] Confirm pre-configured algorithm (V2m or other)
- [ ] Define export format requirements
- [ ] Confirm which statistics to display

**Implementation Plan** (after specification):
1. Gather final requirements from shift managers
2. Update FEAT-019 spec based on feedback
3. Delete old `app/user_ui.py` stub
4. Create new `app/user_ui.py` from scratch (~200 lines)
5. Extract components to `app/ui/user_components/`
6. Test with real shift managers
7. Deploy to port 8502

**Estimated Effort**: 3-4 hours (once specification complete)

---

## Development Workflow

### Modifying Admin UI (FEAT-010)

**⚠️ IMPORTANT**: Admin UI is STABLE - avoid unnecessary changes.

**If changes are needed**:
```bash
# 1. Check Feature Registry status
grep "FEAT-010" FEATURE_REGISTRY_DONE.md FEATURE_REGISTRY_INPROGRESS.md

# 2. Read Testing Checklist
cat docs/07-processes/TESTING_CHECKLIST.md

# 3. Run existing tests (baseline)
pytest tests/test_admin_ui.py -v

# 4. Make incremental changes
# Edit app/admin_ui.py or app/ui/tabs/*.py

# 5. Test after each change
streamlit run app/admin_ui.py --server.port 8501

# 6. Update documentation
# Update FEATURE_REGISTRY_DONE.md / FEATURE_REGISTRY_INPROGRESS.md FEAT-010 section

# 7. Commit with descriptive message
git add app/admin_ui.py docs/
git commit -m "feat(admin-ui): [description]"
```

### Implementing User UI (FEAT-019)

**When specification is ready**:
```bash
# 1. Read final user requirements
cat docs/requirements/user_ui_specification.md

# 2. Update FEAT-019 in Feature Registry
# Incorporate user feedback into specification

# 3. Delete old stub
git rm app/user_ui.py

# 4. Create new user_ui.py from scratch
# Use admin_ui.py as reference, but simplify drastically

# 5. Extract reusable components
mkdir -p app/ui/user_components/
# Create file_upload_simple.py, results_display_simple.py

# 6. Test with real data
streamlit run app/user_ui.py --server.port 8502

# 7. User acceptance testing
# Have shift managers test the interface

# 8. Documentation
# Update FEAT-019 status to STABLE
# Add session report

# 9. Commit
git add app/user_ui.py app/ui/user_components/ docs/
git commit -m "feat(user-ui): Implement simplified shift manager interface"
```

---

## Testing Strategy

### Admin UI Testing

**Manual Testing** (current approach):
- Launch app: `streamlit run app/admin_ui.py`
- Test each of 8 tabs manually
- Verify all features work
- Document in session reports

**Automated Testing** (future):
- Playwright/Selenium for UI automation
- Mock data for consistent tests
- Screenshot comparison for visual regression

### User UI Testing

**User Acceptance Testing** (planned):
1. Create test scenarios with real shift managers
2. Measure time to complete tasks (upload → generate → download)
3. Gather feedback on UI clarity and usability
4. Iterate based on feedback

**Automated Testing** (planned):
- Test file upload validation
- Test wave generation with sample data
- Test download functionality

---

## Deployment Architecture

### Development Environment

```bash
# Terminal 1: Admin UI
conda activate picker_optimization
streamlit run app/admin_ui.py --server.port 8501

# Terminal 2: User UI (when ready)
conda activate picker_optimization
streamlit run app/user_ui.py --server.port 8502
```

### Production Environment (Planned)

**Docker Compose Configuration**:
```yaml
version: '3.8'

services:
  admin-ui:
    build: .
    command: streamlit run app/admin_ui.py --server.port 8501
    ports:
      - "8501:8501"
    environment:
      - ENV=production
    networks:
      - admin-network
    restart: unless-stopped

  user-ui:
    build: .
    command: streamlit run app/user_ui.py --server.port 8502
    ports:
      - "8502:8502"
    environment:
      - ENV=production
    networks:
      - production-network
    restart: unless-stopped

networks:
  admin-network:
    driver: bridge
  production-network:
    driver: bridge
```

**Benefits**:
- Separate containers for isolation
- Different network access policies
- Independent scaling (user UI needs more instances)
- Easier backup/restore

---

## Security Considerations

### Admin UI Security

**Access Control**:
- Restrict to admin network only
- Require authentication (future: integrate with company SSO)
- Audit log for configuration changes

**Risks**:
- Admin can change critical parameters
- Can rebuild distance matrix (resource-intensive)
- Can delete data

### User UI Security

**Access Control**:
- Production network access (shift managers only)
- Read-only access to configuration
- No diagnostic or admin features

**Risks**:
- Minimal - can only generate waves with pre-approved settings
- File upload validation needed (malicious Excel files)

---

## Future Enhancements

### Admin UI (FEAT-010)

**Planned Improvements**:
1. Add user authentication (SSO integration)
2. Add audit logging for all configuration changes
3. Add data backup/restore functionality
4. Add scheduled wave generation
5. Add email notifications for wave completion

### User UI (FEAT-019)

**Planned Improvements** (after initial implementation):
1. Add drag-and-drop file upload
2. Add wave history (view previous waves)
3. Add real-time progress bar during generation
4. Add basic error diagnostics (if wave fails)
5. Add mobile-responsive design (tablet support)

---

## Related Documentation

- **FEATURE_REGISTRY_DONE.md / FEATURE_REGISTRY_INPROGRESS.md**: Source of truth for FEAT-010 and FEAT-019
- **docs/06-session-reports/**: Historical development sessions
- **docs/07-processes/TESTING_CHECKLIST.md**: Testing procedures
- **app/admin_ui.py**: Admin UI implementation (1,029 lines)
- **app/user_ui.py**: User UI stub (to be replaced)

---

## Contact and Ownership

**Admin UI (FEAT-010)**:
- **Owner**: IT Department
- **Maintainer**: Development Team
- **Status**: STABLE - production ready

**User UI (FEAT-019)**:
- **Owner**: Operations (Shift Managers)
- **Maintainer**: Development Team
- **Status**: DESIGN - awaiting specification

**Questions**: Refer to Feature Registry or create issue in project tracker

---

**Last Updated**: 2025-12-07
**Next Review**: After User UI specification is gathered
**Document Owner**: Development Team
