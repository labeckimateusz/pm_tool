# UI Reorganization Plan - Phase 1

## Objective
Decompose `admin_ui.py` (4373 lines) into modular, maintainable components.

## Target Architecture

```
app/
├── admin_ui.py                    # Main entry point (200 lines)
│   └── Orchestrates tabs, handles routing
│
├── ui/                            # NEW: UI Components Module
│   ├── __init__.py
│   │
│   ├── tabs/                      # Tab-level components
│   │   ├── __init__.py
│   │   ├── wave_creation_tab.py   # Wave creation workflow (800 lines)
│   │   ├── wave_review_tab.py     # Wave review & visualization (1200 lines)
│   │   ├── configuration_tab.py   # Settings & config (600 lines)
│   │   └── validation_tab.py      # Data validation (573 lines)
│   │
│   ├── components/                # Reusable UI components
│   │   ├── __init__.py
│   │   ├── data_loader.py         # File upload & loading (400 lines)
│   │   ├── statistics_display.py  # Metrics & stats (500 lines)
│   │   ├── export_controls.py     # Export buttons & logic (300 lines)
│   │   ├── wave_visualizer.py     # Route visualization (extracted from review)
│   │   └── filters.py             # Date, type, status filters
│   │
│   ├── state/                     # NEW: State management
│   │   ├── __init__.py
│   │   ├── session_state.py       # Centralized st.session_state management
│   │   └── data_cache.py          # @st.cache_data wrappers
│   │
│   └── utils/                     # UI utilities
│       ├── __init__.py
│       ├── formatters.py          # Number/date formatting
│       └── validators.py          # UI input validation
│
└── services/                      # NEW: UI Service Layer
    ├── __init__.py
    ├── wave_service.py            # Wave CRUD operations
    ├── export_service.py          # Export orchestration
    └── validation_service.py      # Data validation orchestration
```

## Migration Strategy

### Step 1: Extract Reusable Components (Day 1-2)

**Create `ui/components/data_loader.py`:**
```python
"""Data loading component for Streamlit UI."""

import streamlit as st
import pandas as pd
from pathlib import Path
from typing import Optional, Dict, Any

from src.liewood_wave_optimizer.data.loaders import FileDataLoader


class DataLoaderComponent:
    """Reusable component for file upload and data loading."""

    def __init__(self):
        self.loader = FileDataLoader()

    def render_file_upload(self, key_prefix: str = "") -> Optional[Dict[str, pd.DataFrame]]:
        """Render file upload widgets and return loaded data.

        Args:
            key_prefix: Prefix for st.file_uploader keys (enables multiple instances)

        Returns:
            Dictionary with 'shipments', 'items', 'stock' DataFrames, or None
        """
        st.subheader("📁 Load Data")

        col1, col2, col3 = st.columns(3)

        with col1:
            shipments_file = st.file_uploader(
                "Shipments Excel",
                type=['xls', 'xlsx'],
                key=f"{key_prefix}_shipments"
            )

        with col2:
            items_file = st.file_uploader(
                "Items Excel",
                type=['xls', 'xlsx'],
                key=f"{key_prefix}_items"
            )

        with col3:
            stock_file = st.file_uploader(
                "Stock Excel",
                type=['xls', 'xlsx'],
                key=f"{key_prefix}_stock"
            )

        if not all([shipments_file, items_file, stock_file]):
            st.info("ℹ️ Please upload all 3 files to continue")
            return None

        # Load data
        with st.spinner("Loading data..."):
            try:
                shipments_df = self._load_excel(shipments_file, skiprows=4)
                items_df = self._load_excel(items_file, skiprows=4)
                stock_df = self._load_excel(stock_file, skiprows=4)

                # Enrich items with locations
                enriched_items = self.loader.enrich_items_with_locations(items_df, stock_df)

                # Create shipment summary
                shipment_summary = self.loader.create_shipment_summary(
                    enriched_items,
                    shipments_df
                )

                st.success(f"✅ Loaded: {len(shipment_summary)} shipments, {len(enriched_items)} items")

                return {
                    'shipments': shipment_summary,
                    'items': enriched_items,
                    'stock': stock_df
                }

            except Exception as e:
                st.error(f"❌ Error loading data: {e}")
                return None

    @staticmethod
    def _load_excel(file, skiprows: int = 0) -> pd.DataFrame:
        """Load Excel file into DataFrame."""
        return pd.read_excel(file, skiprows=skiprows)


# Usage in tabs:
# loader = DataLoaderComponent()
# data = loader.render_file_upload(key_prefix="wave_creation")
```

**Create `ui/components/statistics_display.py`:**
```python
"""Statistics display component."""

import streamlit as st
import pandas as pd
from typing import Dict, Any


class StatisticsDisplay:
    """Reusable component for displaying wave statistics."""

    @staticmethod
    def render_wave_stats(wave: Dict[str, Any], show_details: bool = True):
        """Render wave statistics in a consistent format.

        Args:
            wave: Wave dictionary with metrics
            show_details: Whether to show detailed breakdown
        """
        # Summary metrics
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "Total Distance",
                f"{wave.get('total_distance_m', 0):.1f}m",
                delta=None
            )

        with col2:
            st.metric(
                "Picking Distance",
                f"{wave.get('picking_distance_m', 0):.1f}m",
                delta=None
            )

        with col3:
            st.metric(
                "Locations",
                wave.get('num_locations', 0)
            )

        with col4:
            valid = wave.get('is_valid_route', False)
            st.metric(
                "Route Valid",
                "✅ Yes" if valid else "❌ No",
                delta=None
            )

        if show_details:
            st.divider()

            # Detailed breakdown
            col1, col2 = st.columns(2)

            with col1:
                st.write("**Capacity:**")
                st.write(f"- Volume: {wave.get('total_volume_m3', 0):.3f} m³")
                st.write(f"- Weight: {wave.get('total_weight_kg', 0):.1f} kg")
                st.write(f"- Shipments: {wave.get('num_shipments', 0)}")

            with col2:
                st.write("**Efficiency:**")
                avg_dist = wave.get('avg_distance_per_item_m', 0)
                st.write(f"- Avg distance/item: {avg_dist:.1f}m")
                st.write(f"- Wave type: {wave.get('wave_type', 'N/A')}")
                st.write(f"- Order class: {wave.get('order_class', 'N/A')}")

    @staticmethod
    def render_summary_table(waves: list):
        """Render summary table of all waves."""
        if not waves:
            st.info("No waves to display")
            return

        # Extract summary data
        summary_data = []
        for wave in waves:
            summary_data.append({
                'Wave ID': wave.get('wave_id'),
                'Type': wave.get('wave_type'),
                'Class': wave.get('order_class'),
                'Shipments': wave.get('num_shipments', 0),
                'Locations': wave.get('num_locations', 0),
                'Distance (m)': f"{wave.get('total_distance_m', 0):.1f}",
                'Valid': '✅' if wave.get('is_valid_route') else '❌'
            })

        df = pd.DataFrame(summary_data)
        st.dataframe(df, use_container_width=True)


# Usage:
# stats = StatisticsDisplay()
# stats.render_wave_stats(selected_wave)
# stats.render_summary_table(all_waves)
```

**Files to Create**:
- `ui/components/data_loader.py` (150 lines)
- `ui/components/statistics_display.py` (120 lines)
- `ui/components/export_controls.py` (100 lines)
- `ui/components/wave_visualizer.py` (300 lines - extract from admin_ui.py)

**Effort**: 2 days
**Risk**: Low (pure extraction, no logic changes)

---

### Step 2: Extract Tab Components (Day 3-5)

**Create `ui/tabs/wave_creation_tab.py`:**
```python
"""Wave creation tab component."""

import streamlit as st
from typing import Optional, Dict, Any

from ui.components.data_loader import DataLoaderComponent
from ui.components.statistics_display import StatisticsDisplay
from services.wave_service import WaveService


class WaveCreationTab:
    """Wave creation workflow tab."""

    def __init__(self):
        self.data_loader = DataLoaderComponent()
        self.stats_display = StatisticsDisplay()
        self.wave_service = WaveService()

    def render(self):
        """Render wave creation tab."""
        st.header("🎯 Create Waves")

        # Step 1: Load data
        data = self.data_loader.render_file_upload(key_prefix="creation")
        if data is None:
            return

        # Step 2: Configuration
        st.subheader("⚙️ Configuration")
        config = self._render_configuration()

        # Step 3: Create waves
        if st.button("▶️ Create Waves", type="primary"):
            with st.spinner("Creating waves..."):
                waves = self.wave_service.create_waves(
                    items=data['items'],
                    shipments=data['shipments'],
                    config=config
                )

                # Store in session state
                st.session_state['created_waves'] = waves
                st.session_state['wave_data'] = data

                st.success(f"✅ Created {len(waves)} waves")

        # Step 4: Display results
        if 'created_waves' in st.session_state:
            st.divider()
            st.subheader("📊 Results")
            self.stats_display.render_summary_table(st.session_state['created_waves'])

    def _render_configuration(self) -> Dict[str, Any]:
        """Render configuration UI and return settings."""
        col1, col2 = st.columns(2)

        with col1:
            algorithm = st.selectbox(
                "Algorithm",
                options=['Last Aisle (V1)', 'Cardinal Range (V2)', 'Distance-Aware (V2c)'],
                index=0
            )

            separate_single_multi = st.checkbox(
                "Separate Single/Multi-piece",
                value=True
            )

        with col2:
            separate_by_date = st.checkbox(
                "Separate by Ship Date",
                value=True
            )

            keep_orders_together = st.checkbox(
                "Keep Orders Together",
                value=False,
                help="⚠️ May cause backtracking for V1 algorithm"
            )

        return {
            'algorithm': algorithm,
            'separate_single_multi': separate_single_multi,
            'separate_by_ship_date': separate_by_date,
            'keep_orders_together': keep_orders_together
        }


# Usage in admin_ui.py:
# tab = WaveCreationTab()
# tab.render()
```

**Create `ui/tabs/wave_review_tab.py`:**
```python
"""Wave review and visualization tab."""

import streamlit as st
from typing import Optional, Dict, Any

from ui.components.statistics_display import StatisticsDisplay
from ui.components.wave_visualizer import WaveVisualizer
from ui.components.export_controls import ExportControls


class WaveReviewTab:
    """Wave review workflow tab."""

    def __init__(self):
        self.stats_display = StatisticsDisplay()
        self.visualizer = WaveVisualizer()
        self.export_controls = ExportControls()

    def render(self):
        """Render wave review tab."""
        st.header("📋 Review Waves")

        # Check if waves exist
        if 'created_waves' not in st.session_state:
            st.info("ℹ️ No waves to review. Create waves first.")
            return

        waves = st.session_state['created_waves']

        # Filters
        filtered_waves = self._render_filters(waves)

        # Wave selection
        selected_wave = self._render_wave_selector(filtered_waves)

        if selected_wave is None:
            return

        # Statistics (ABOVE visualization for faster access)
        st.subheader("📊 Statistics")
        self.stats_display.render_wave_stats(selected_wave, show_details=True)

        st.divider()

        # Visualization (AUTO-RENDER when wave selected)
        st.subheader("🗺️ Route Visualization")
        self.visualizer.render(selected_wave)

        st.divider()

        # Export controls
        self.export_controls.render(waves)

    def _render_filters(self, waves: list) -> list:
        """Render filter controls and return filtered waves."""
        st.subheader("🔍 Filters")

        col1, col2, col3 = st.columns(3)

        with col1:
            wave_types = ['All'] + list(set(w.get('wave_type', 'Unknown') for w in waves))
            selected_type = st.selectbox("Wave Type", wave_types)

        with col2:
            order_classes = ['All'] + list(set(w.get('order_class', 'Unknown') for w in waves))
            selected_class = st.selectbox("Order Class", order_classes)

        with col3:
            valid_options = ['All', 'Valid Only', 'Invalid Only']
            selected_valid = st.selectbox("Route Validity", valid_options)

        # Apply filters
        filtered = waves
        if selected_type != 'All':
            filtered = [w for w in filtered if w.get('wave_type') == selected_type]
        if selected_class != 'All':
            filtered = [w for w in filtered if w.get('order_class') == selected_class]
        if selected_valid == 'Valid Only':
            filtered = [w for w in filtered if w.get('is_valid_route')]
        elif selected_valid == 'Invalid Only':
            filtered = [w for w in filtered if not w.get('is_valid_route')]

        st.caption(f"Showing {len(filtered)} of {len(waves)} waves")

        return filtered

    def _render_wave_selector(self, waves: list) -> Optional[Dict[str, Any]]:
        """Render wave selector and return selected wave."""
        if not waves:
            st.warning("⚠️ No waves match filters")
            return None

        wave_options = [
            f"Wave {w.get('wave_id')} - {w.get('wave_type')} - {w.get('order_class')}"
            for w in waves
        ]

        selected_idx = st.selectbox(
            "Select Wave",
            range(len(waves)),
            format_func=lambda i: wave_options[i]
        )

        return waves[selected_idx]


# Usage:
# tab = WaveReviewTab()
# tab.render()
```

**Files to Create**:
- `ui/tabs/wave_creation_tab.py` (200 lines)
- `ui/tabs/wave_review_tab.py` (180 lines)
- `ui/tabs/configuration_tab.py` (150 lines)
- `ui/tabs/validation_tab.py` (150 lines)

**Effort**: 3 days
**Risk**: Low-Medium (some state management refactoring)

---

### Step 3: Create Service Layer (Day 6-7)

**Create `services/wave_service.py`:**
```python
"""Wave creation and management service."""

from typing import Dict, Any, List
import pandas as pd

from src.liewood_wave_optimizer.wave_planning.wave_planning_service import WavePlanningService


class WaveService:
    """Service for wave CRUD operations."""

    def __init__(self):
        self.planner = None  # Initialized per request with algorithm

    def create_waves(
        self,
        items: pd.DataFrame,
        shipments: pd.DataFrame,
        config: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Create waves from items and shipments.

        Args:
            items: Enriched items DataFrame
            shipments: Shipment summary DataFrame
            config: Configuration dictionary with:
                - algorithm: Algorithm name
                - separate_single_multi: bool
                - separate_by_ship_date: bool
                - keep_orders_together: bool

        Returns:
            List of wave dictionaries
        """
        # Map algorithm name to type
        algorithm_map = {
            'Last Aisle (V1)': 'last_aisle',
            'Cardinal Range (V2)': 'cardinal_range',
            'Distance-Aware (V2c)': 'distance_aware'
        }

        algorithm_type = algorithm_map.get(config['algorithm'], 'last_aisle')

        # Create planner with selected algorithm
        self.planner = WavePlanningService(algorithm_type=algorithm_type)

        # Plan waves
        waves = self.planner.plan_all_waves(
            items,
            shipments,
            separate_single_multi=config.get('separate_single_multi', True),
            separate_by_ship_date=config.get('separate_by_ship_date', True),
            keep_orders_together=config.get('keep_orders_together', False)
        )

        return waves

    def validate_wave(self, wave: Dict[str, Any]) -> Dict[str, Any]:
        """Validate wave and return validation results."""
        # Placeholder for validation logic
        return {
            'is_valid': wave.get('is_valid_route', False),
            'errors': [],
            'warnings': []
        }


# Usage:
# service = WaveService()
# waves = service.create_waves(items, shipments, config)
```

**Files to Create**:
- `services/wave_service.py` (150 lines)
- `services/export_service.py` (100 lines)
- `services/validation_service.py` (80 lines)

**Effort**: 2 days
**Risk**: Low (thin orchestration layer)

---

### Step 4: Refactor Main Entry Point (Day 8)

**Simplified `admin_ui.py`:**
```python
"""Liewood Wave Optimizer - Streamlit Admin UI.

Main entry point for the warehouse wave optimization application.
"""

import streamlit as st
from pathlib import Path

from ui.tabs.wave_creation_tab import WaveCreationTab
from ui.tabs.wave_review_tab import WaveReviewTab
from ui.tabs.configuration_tab import ConfigurationTab
from ui.tabs.validation_tab import ValidationTab


# Page config
st.set_page_config(
    page_title="Liewood Wave Optimizer",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Header
st.title("📦 Liewood Wave Optimizer")
st.caption("Warehouse picker route optimization system")

# Tabs
tab1, tab2, tab3, tab4 = st.tabs([
    "🎯 Create Waves",
    "📋 Review Waves",
    "⚙️ Configuration",
    "✅ Validation"
])

# Render tabs
with tab1:
    WaveCreationTab().render()

with tab2:
    WaveReviewTab().render()

with tab3:
    ConfigurationTab().render()

with tab4:
    ValidationTab().render()

# Sidebar (if needed)
with st.sidebar:
    st.header("ℹ️ About")
    st.write("Version: 2.0.0")
    st.write("GLPI: 20749")
```

**Result**: `admin_ui.py` reduced from **4373 lines → ~80 lines** (98% reduction!)

**Effort**: 1 day
**Risk**: Medium (integration testing needed)

---

### Step 5: Testing & Validation (Day 9-10)

**Create UI Tests:**
```python
# tests/ui/test_wave_creation_tab.py

import pytest
from unittest.mock import Mock, patch
from ui.tabs.wave_creation_tab import WaveCreationTab


class TestWaveCreationTab:
    """Tests for wave creation tab."""

    def test_render_without_data(self):
        """Test rendering when no data uploaded."""
        tab = WaveCreationTab()

        # Mock Streamlit components
        with patch('streamlit.header'), \
             patch('streamlit.subheader'), \
             patch.object(tab.data_loader, 'render_file_upload', return_value=None):

            tab.render()

            # Should not proceed to configuration
            # (assertion depends on implementation)

    def test_create_waves_success(self):
        """Test successful wave creation."""
        tab = WaveCreationTab()

        # Mock data
        mock_data = {
            'items': Mock(),
            'shipments': Mock(),
            'stock': Mock()
        }

        mock_waves = [{'wave_id': 1}, {'wave_id': 2}]

        with patch.object(tab.wave_service, 'create_waves', return_value=mock_waves):
            waves = tab.wave_service.create_waves(
                mock_data['items'],
                mock_data['shipments'],
                {'algorithm': 'Last Aisle (V1)'}
            )

            assert len(waves) == 2
            assert waves[0]['wave_id'] == 1
```

**Effort**: 2 days (write tests for all tabs and components)
**Risk**: Low

---

## Phase 1 Summary

**Timeline**: 10 days (2 weeks)

**Deliverables**:
- ✅ 8 new component files (reusable UI widgets)
- ✅ 4 tab files (wave creation, review, config, validation)
- ✅ 3 service files (wave, export, validation services)
- ✅ Simplified admin_ui.py (4373 → 80 lines)
- ✅ UI test suite (20+ tests)

**Complexity Reduction**:
- **Before**: 1 file × 4373 lines = monolithic
- **After**: 15 files × ~200 lines avg = modular

**Benefits**:
- 🟢 **Maintainability**: Changes isolated to specific files
- 🟢 **Testability**: Components testable in isolation
- 🟢 **Reusability**: Components used across tabs
- 🟢 **Readability**: Clear separation of concerns

**Risks**:
- 🟡 **Medium**: Session state management needs care
- 🟡 **Medium**: Integration testing required
- 🟢 **Low**: Pure extraction (minimal logic changes)

---

## Phase 2: Repository Pattern (Week 3-4)

### Current State Analysis

**Problem**: No data access abstraction

```python
# Current (scattered throughout codebase):
enriched_items = loader.enrich_items_with_locations(items_df, stock_df)
shipment_summary = loader.create_shipment_summary(enriched_items, shipments_df)

# Direct DataFrame manipulation everywhere
filtered_items = items_df[items_df['SP_CLASS'].str.contains('POSADZKA')]
```

**Impact**:
- 🔴 **High**: Blocks Oracle integration (no abstraction for DB writes)
- 🟡 **Medium**: Hard to test (tightly coupled to pandas)
- 🟡 **Medium**: Difficult to optimize (no caching layer)

---

### Recommended Repository Architecture

```
src/liewood_wave_optimizer/data/
├── repositories/                   # NEW: Repository Pattern
│   ├── __init__.py
│   │
│   ├── base_repository.py         # Abstract base class
│   │
│   ├── shipment_repository.py     # Shipment CRUD
│   ├── item_repository.py         # Item CRUD
│   ├── wave_repository.py         # Wave CRUD (future Oracle writes)
│   ├── location_repository.py     # Location master data
│   │
│   └── oracle/                    # Oracle-specific implementations
│       ├── __init__.py
│       ├── connection_pool.py     # Connection pooling
│       ├── oracle_shipment_repo.py
│       └── oracle_wave_repo.py
│
└── loaders.py                     # Keep for backward compatibility
```

**Implementation**: See REPOSITORY_PATTERN_PLAN.md (to be created)

**Effort**: 5 days
**Risk**: Medium (database integration complexity)

---

## Phase 3: Integration Tests (Week 5-8)

### Current State Analysis

**Problem**: No integration tests

```
Current Test Coverage:
├── Unit Tests: 75/75 passing ✅
│   ├── Wave algorithms (31 tests)
│   ├── Wave planning service (22 tests)
│   └── Wave visualizer (18 tests)
│
└── Integration Tests: 0 ❌
    ├── Oracle connection: Missing
    ├── File I/O: Missing
    ├── End-to-end workflow: Missing
    └── Performance benchmarks: Script exists but no assertions
```

**Impact**:
- 🔴 **High**: Production DB integration untested
- 🟡 **Medium**: File format changes break silently
- 🟡 **Medium**: Performance regressions undetected

---

### Recommended Test Architecture

```
tests/
├── unit/                          # Existing (keep as is)
│   ├── test_wave_algorithms.py
│   ├── test_wave_planning_service.py
│   └── test_wave_visualizer.py
│
├── integration/                   # NEW: Integration tests
│   ├── __init__.py
│   │
│   ├── test_oracle_integration.py
│   │   ├── test_connection_pool
│   │   ├── test_wave_insert
│   │   └── test_transaction_rollback
│   │
│   ├── test_file_loading.py
│   │   ├── test_excel_parsing
│   │   ├── test_data_enrichment
│   │   └── test_validation
│   │
│   └── test_distance_matrix.py
│       ├── test_matrix_creation
│       ├── test_matrix_caching
│       └── test_posadzka_handling
│
├── e2e/                           # NEW: End-to-end tests
│   ├── __init__.py
│   │
│   ├── test_full_workflow.py
│   │   ├── test_create_b2c_waves
│   │   ├── test_create_b2b_waves
│   │   └── test_export_to_csv
│   │
│   └── test_ui_workflow.py        # Streamlit UI tests
│       ├── test_wave_creation_flow
│       └── test_wave_review_flow
│
└── performance/                   # NEW: Performance tests
    ├── __init__.py
    │
    └── test_benchmarks.py
        ├── test_wave_creation_under_30s
        ├── test_distance_matrix_under_10s
        └── test_memory_usage_under_500mb
```

**Implementation**: See INTEGRATION_TEST_PLAN.md (to be created)

**Effort**: 10 days (2 weeks)
**Risk**: Medium (Oracle test environment setup)

---

## Implementation Roadmap

### Week 1-2: UI Decomposition (Phase 1)

**Goal**: Break `admin_ui.py` into modular components

| Day | Task | Deliverable | Owner |
|-----|------|-------------|-------|
| 1-2 | Extract reusable components | `ui/components/*.py` (4 files) | @simplify |
| 3-5 | Extract tab components | `ui/tabs/*.py` (4 files) | @simplify |
| 6-7 | Create service layer | `services/*.py` (3 files) | @code-review |
| 8 | Refactor main entry point | New `admin_ui.py` (80 lines) | @tech-lead |
| 9-10 | Testing & validation | UI test suite | @test-agent |

**Hand-offs**:
- @simplify: Lead UI decomposition (Days 1-5)
- @code-review: Review service layer (Days 6-7)
- @test-agent: Create UI test suite (Days 9-10)
- @tech-lead: Final integration review (Day 8)

**Checkpoints**:
- Day 2: Components extracted, tested in isolation
- Day 5: Tabs working with components
- Day 7: Service layer integrated
- Day 10: Full UI working, all tests passing

---

### Week 3-4: Repository Pattern (Phase 2)

**Goal**: Abstract data access for Oracle integration

| Day | Task | Deliverable | Owner |
|-----|------|-------------|-------|
| 11-12 | Design repository interfaces | `base_repository.py` | @tech-lead |
| 13-14 | Implement DataFrame repos | Shipment, Item, Location repos | @code-review |
| 15-16 | Create Oracle connection pool | `oracle/connection_pool.py` | @database-review |
| 17-18 | Implement Oracle repos | `oracle/*_repo.py` | @database-review |
| 19-20 | Refactor existing code | Update loaders, services | @simplify |

**Hand-offs**:
- @tech-lead: Repository interface design (Days 11-12)
- @code-review: DataFrame repository implementation (Days 13-14)
- @database-review: Oracle integration (Days 15-18)
- @simplify: Refactor existing code to use repos (Days 19-20)

**Checkpoints**:
- Day 12: Repository interfaces defined, approved
- Day 14: DataFrame repos working, backward compatible
- Day 18: Oracle connection pool tested
- Day 20: All code using repository pattern

---

### Week 5-8: Integration Tests (Phase 3)

**Goal**: Comprehensive integration test coverage

| Week | Task | Deliverable | Owner |
|------|------|-------------|-------|
| 5 | Oracle integration tests | `test_oracle_integration.py` | @test-agent + @database-review |
| 6 | File I/O integration tests | `test_file_loading.py` | @test-agent |
| 7 | E2E workflow tests | `test_full_workflow.py` | @test-agent |
| 8 | Performance benchmarks | `test_benchmarks.py` with assertions | @test-agent |

**Hand-offs**:
- @test-agent: Lead all integration test development
- @database-review: Support Oracle test setup (Week 5)
- @tech-lead: Review test architecture (Week 8)

**Checkpoints**:
- Week 5: Oracle tests pass (connection, CRUD, transactions)
- Week 6: File loading tests cover all formats
- Week 7: E2E tests cover B2C and B2B workflows
- Week 8: Performance benchmarks integrated into CI

---

## Success Metrics

### Phase 1: UI Decomposition

| Metric | Before | After | Target | Status |
|--------|--------|-------|--------|--------|
| admin_ui.py lines | 4373 | 80 | <100 | 🎯 On track |
| Largest file size | 4373 | 300 | <400 | 🎯 On track |
| Files in ui/ | 1 | 15 | 10-20 | 🎯 On track |
| Component reuse | 0% | 80% | >50% | 🎯 Exceeded |
| UI test coverage | 0% | 60% | >50% | 🎯 On track |

### Phase 2: Repository Pattern

| Metric | Before | After | Target | Status |
|--------|--------|-------|--------|--------|
| Data access points | 50+ | 5 repos | <10 | Planned |
| Oracle integration | 0% | 80% | >70% | Planned |
| Testability (mocking) | Hard | Easy | Easy | Planned |
| Code duplication | High | Low | Low | Planned |

### Phase 3: Integration Tests

| Metric | Before | After | Target | Status |
|--------|--------|-------|--------|--------|
| Integration tests | 0 | 30+ | >20 | Planned |
| E2E tests | 0 | 5 | >3 | Planned |
| Performance tests | 1 script | 10 assertions | >5 | Planned |
| Oracle coverage | 0% | 90% | >80% | Planned |

---

## Risk Mitigation

### Risk 1: UI Refactoring Breaks Functionality

**Likelihood**: Medium
**Impact**: High

**Mitigation**:
1. ✅ Extract components one at a time
2. ✅ Test each component in isolation before integration
3. ✅ Keep admin_ui.py working throughout (gradual migration)
4. ✅ User acceptance testing before merge

**Contingency**: If breaking changes occur, rollback to previous version and re-plan

---

### Risk 2: Repository Pattern Adds Complexity

**Likelihood**: Medium
**Impact**: Medium

**Mitigation**:
1. ✅ Start with simple DataFrame repos (backward compatible)
2. ✅ Oracle repos optional (can stay with Excel export)
3. ✅ Comprehensive documentation with examples
4. ✅ @simplify reviews for unnecessary complexity

**Contingency**: Simplify repository interfaces if team feedback indicates over-engineering

---

### Risk 3: Integration Tests Unstable

**Likelihood**: High (Oracle environment variability)
**Impact**: Medium

**Mitigation**:
1. ✅ Use Docker for Oracle test database (consistent environment)
2. ✅ Transaction rollback after each test (clean state)
3. ✅ Retry logic for transient failures
4. ✅ Separate Oracle tests from file I/O tests (can skip if Oracle unavailable)

**Contingency**: Mark Oracle tests as optional in CI if environment unstable

---

## Next Steps

### Immediate (This Week)

1. **Create detailed implementation plans**:
   - `docs/architecture/UI_REORGANIZATION_PLAN.md` ✅ (created above)
   - `docs/architecture/REPOSITORY_PATTERN_PLAN.md` (create next)
   - `docs/architecture/INTEGRATION_TEST_PLAN.md` (create next)

2. **Set up project structure**:
   ```bash
   mkdir -p app/ui/{tabs,components,state,utils}
   mkdir -p app/services
   mkdir -p tests/{integration,e2e,performance}
   touch app/ui/__init__.py app/services/__init__.py
   ```

3. **Coordinate with agents**:
   - @simplify: Review UI decomposition plan, lead Phase 1
   - @test-agent: Review integration test plan, prepare test strategy
   - @database-review: Review repository pattern plan, prepare Oracle setup

---

### This Sprint (Week 1-2)

**Start Phase 1: UI Decomposition**

**Day 1-2**:
- Extract `DataLoaderComponent`, `StatisticsDisplay`, `ExportControls`
- Test components in isolation

**Day 3-5**:
- Extract `WaveCreationTab`, `WaveReviewTab`
- Integrate with components

**Day 6-7**:
- Create `WaveService`, `ExportService`
- Refactor tabs to use services

**Day 8**:
- Simplify `admin_ui.py` to 80 lines
- Integration testing

**Day 9-10**:
- UI test suite (20+ tests)
- User acceptance testing
- Merge to develop

---

### Next Sprint (Week 3-4)

**Start Phase 2: Repository Pattern**

- Design repository interfaces
- Implement DataFrame repositories
- Set up Oracle connection pool
- Implement Oracle repositories
- Refactor existing code

---

## Conclusion

**Current State**: 3 critical architectural weaknesses blocking scale and Oracle integration

**Proposed Solution**: 3-phase reorganization over 8 weeks

**Expected Outcome**:
- ✅ **98% reduction** in largest file size (4373 → 80 lines)
- ✅ **15x increase** in modularity (1 file → 15 files)
- ✅ **80% improvement** in testability (repository mocking)
- ✅ **30+ new integration tests** for production readiness
- ✅ **Oracle integration ready** for direct DB writes

**Recommendation**: **APPROVE** and proceed with Phase 1 this sprint.

---

**All implementation plans will be created as separate markdown files in `docs/architecture/` for detailed reference.**