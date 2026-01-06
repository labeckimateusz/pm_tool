# Tech Lead Audit - Complete Roadmap (7/10 → 9/10)

**Date**: 2025-11-17
**Current Score**: 7.5/10 (improved from 7/10)
**Target Score**: 9/10
**Timeline**: 2-3 months

---

## Audit Results Summary

### Current State
- **God Classes Identified**:
  - distance_matrix.py (1,752 lines) ⚠️
  - converters.py (1,083 lines) ⚠️
- **Test Coverage**: 11% baseline → 88-99% on critical modules ✅
- **Design Patterns**: Minimal usage
- **Code Organization**: Functional but needs refactoring

### Path to 9/10
Complete 12 prioritized improvements focusing on:
1. Test-first refactoring (Priorities 1-3)
2. Design patterns (Priorities 4-7)
3. Architecture improvements (Priorities 8-12)

---

## Complete Priority List (1-12)

### ✅ Priority 1: Value Objects (COMPLETED)

**Status**: DONE (Session 2025-11-17)

**Deliverables**:
- ✅ `src/liewood_wave_optimizer/domain/models.py` (Location, Module)
- ✅ 23 tests, 99% coverage
- ✅ Immutable, validated domain objects

**Impact**: Type-safe operations, foundation for refactoring

**Score Impact**: +0.5 points

---

### 🔄 Priority 2: Distance Matrix Builder Pattern

**Status**: READY (88% test coverage protecting)

**Current Problem**:
- God class: 1,752 lines doing too much
- Mixed responsibilities: calculation, caching, persistence, chunking

**Target Architecture**:
```
distance_matrix.py (1,752 lines)
    ↓
4 Focused Classes:
├─ DistanceCalculator (core distance logic)
├─ DistanceMatrixBuilder (matrix construction)
├─ MatrixCache (caching strategy)
└─ MatrixPersistence (save/load operations)
```

**Estimated Effort**: 2-3 days
**Protection**: 131 tests (88% coverage)
**Risk**: LOW (tests catch regressions)

**Implementation Steps**:
1. Create DistanceCalculator class (extract calculation logic)
2. Create MatrixCache class (extract caching)
3. Create MatrixPersistence class (extract save/load)
4. Refactor DistanceMatrixBuilder (orchestration only)
5. Run all 131 tests after each step
6. Maintain 88%+ coverage

**Dependencies**: None (ready to start)

**Score Impact**: +0.5 points

---

### 🔄 Priority 3: Converter Service Layer

**Status**: READY (88% test coverage protecting)

**Current Problem**:
- God class: 1,083 lines mixing concerns
- Single responsibility violated
- Hard to test individual concerns

**Target Architecture**:
```
converters.py (1,083 lines)
    ↓
5 Service Classes:
├─ LocationParser (parse location strings)
├─ LocationValidator (validate inputs)
├─ ModuleCalculator (module number logic)
├─ CoordinateCalculator (spatial calculations)
└─ DataFrameConverter (batch operations)
```

**Estimated Effort**: 2-3 days
**Protection**: 51 tests (88% coverage)
**Risk**: LOW (tests catch regressions)

**Implementation Steps**:
1. Create LocationParser service
2. Create LocationValidator service
3. Create ModuleCalculator service
4. Create CoordinateCalculator service
5. Create DataFrameConverter (orchestration)
6. Run all 51 tests after each step
7. Maintain 88%+ coverage

**Dependencies**: None (ready to start)

**Documentation Available**:
- ✅ `docs/specifications/testing/CONVERTER_EDGE_CASES.md`
- ✅ `docs/specifications/testing/CONVERTER_TEST_SPEC.md`
- ✅ `docs/processes/REFACTORING_SAFETY_CHECKLIST.md`

**Score Impact**: +0.5 points

---

### 📋 Priority 4: Factory Pattern for Wave Creation

**Status**: QUEUED (after Priority 2 & 3)

**Current Problem**:
- Wave creation logic scattered
- B2C vs B2B wave types not clearly separated
- Hard to add new wave types

**Target Architecture**:
```python
class WaveFactory:
    """Factory for creating different wave types"""

    @staticmethod
    def create_wave(wave_type: str, config: dict) -> Wave:
        if wave_type == "B2C":
            return B2CWave(config)
        elif wave_type == "B2B":
            return B2BWave(config)
        else:
            raise ValueError(f"Unknown wave type: {wave_type}")

class Wave(ABC):
    """Abstract base class for waves"""
    @abstractmethod
    def optimize(self): pass

class B2CWave(Wave):
    """B2C-specific wave logic"""

class B2BWave(Wave):
    """B2B-specific wave logic"""
```

**Estimated Effort**: 1-2 days
**Protection Needed**: Create tests first (target 80%)
**Risk**: MEDIUM (wave logic is critical)

**Implementation Steps**:
1. Write tests for current wave creation (80% target)
2. Create Wave abstract base class
3. Create B2CWave and B2BWave implementations
4. Create WaveFactory
5. Migrate existing wave creation logic
6. Verify all tests pass

**Dependencies**: Priority 2 & 3 complete (cleaner foundation)

**Score Impact**: +0.3 points

---

### 📋 Priority 5: Repository Pattern for Oracle DB

**Status**: QUEUED

**Current Problem**:
- Direct database access scattered
- No connection pooling
- Hard to test (DB coupled)
- No transaction management

**Target Architecture**:
```python
class WaveRepository:
    """Repository for wave data persistence"""

    def __init__(self, db_connection_pool):
        self.pool = db_connection_pool

    def save_wave(self, wave: Wave) -> int:
        """Save wave to Oracle DB"""

    def get_wave(self, wave_id: int) -> Wave:
        """Load wave from Oracle DB"""

    def get_active_waves(self) -> List[Wave]:
        """Get all active waves"""
```

**Estimated Effort**: 2-3 days
**Protection Needed**: Integration tests with Oracle
**Risk**: MEDIUM (database operations)

**Implementation Steps**:
1. Create OracleConnectionPool
2. Create WaveRepository interface
3. Implement OracleWaveRepository
4. Add transaction management
5. Write integration tests
6. Migrate existing DB access

**Dependencies**: Priority 4 (Wave classes defined)

**Score Impact**: +0.3 points

---

### 📋 Priority 6: Facade Pattern for Simplified API

**Status**: QUEUED

**Current Problem**:
- Complex subsystem interactions
- Users need to understand too many classes
- No clear entry point

**Target Architecture**:
```python
class PickerOptimizationFacade:
    """Simplified interface to complex optimization subsystem"""

    def __init__(self):
        self.converter = DataFrameConverter()
        self.distance_matrix = DistanceMatrixBuilder()
        self.wave_factory = WaveFactory()
        self.repository = WaveRepository()

    def optimize_wave(self,
                      orders_df: pd.DataFrame,
                      wave_type: str = "B2C") -> Wave:
        """One-call optimization"""
        # Convert locations
        locations = self.converter.convert(orders_df)

        # Build/load distance matrix
        matrix = self.distance_matrix.get_or_build(locations)

        # Create and optimize wave
        wave = self.wave_factory.create_wave(wave_type, matrix)
        wave.optimize()

        # Save to DB
        self.repository.save_wave(wave)

        return wave
```

**Estimated Effort**: 1-2 days
**Protection Needed**: Integration tests
**Risk**: LOW (wraps existing functionality)

**Dependencies**: Priorities 2-5 (all subsystems refactored)

**Score Impact**: +0.2 points

---

### 📋 Priority 7: Strategy Pattern for Distance Metrics

**Status**: PARTIALLY DONE

**Current State**:
- WarehouseMetric exists (realistic picker movement)
- ManhattanMetric exists (simple calculation)
- Strategy pattern partially implemented

**Enhancement Needed**:
```python
class DistanceMetricStrategy(ABC):
    """Abstract strategy for distance calculations"""

    @abstractmethod
    def calculate_distance(self, loc1: str, loc2: str) -> float:
        pass

class WarehouseMetric(DistanceMetricStrategy):
    """Realistic picker movement (current default)"""

class ManhattanMetric(DistanceMetricStrategy):
    """Simple Manhattan distance"""

class EuclideanMetric(DistanceMetricStrategy):
    """Euclidean distance (for comparison)"""

class CustomMetric(DistanceMetricStrategy):
    """User-defined custom metric"""
```

**Estimated Effort**: 1 day
**Protection Needed**: Tests for each metric
**Risk**: LOW (existing metrics work)

**Dependencies**: Priority 2 (DistanceCalculator refactored)

**Score Impact**: +0.2 points

---

### 📋 Priority 8: Observer Pattern for UI State Management

**Status**: QUEUED

**Current Problem**:
- Streamlit UI tightly coupled to business logic
- Hard to update UI from background tasks
- No clear separation of concerns

**Target Architecture**:
```python
class OptimizationObserver(ABC):
    """Observer for optimization progress"""

    @abstractmethod
    def on_progress(self, percent: int, message: str):
        pass

class StreamlitObserver(OptimizationObserver):
    """Update Streamlit progress bar"""

    def on_progress(self, percent: int, message: str):
        st.progress(percent / 100)
        st.write(message)

class WaveOptimizer:
    """Observable wave optimizer"""

    def __init__(self):
        self.observers: List[OptimizationObserver] = []

    def attach(self, observer: OptimizationObserver):
        self.observers.append(observer)

    def notify(self, percent: int, message: str):
        for observer in self.observers:
            observer.on_progress(percent, message)
```

**Estimated Effort**: 1-2 days
**Protection Needed**: UI tests
**Risk**: MEDIUM (UI changes visible to users)

**Dependencies**: Priority 4 (Wave classes defined)

**Score Impact**: +0.2 points

---

### 📋 Priority 9: Singleton Pattern for Configuration

**Status**: QUEUED

**Current Problem**:
- Configuration loaded multiple times
- No single source of truth
- YAML files read repeatedly

**Target Architecture**:
```python
class WarehouseConfig:
    """Singleton configuration manager"""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._load_config()
        return cls._instance

    def _load_config(self):
        """Load all YAML configs once"""
        self.warehouse_setup = load_yaml("warehouse_setup.yaml")
        self.sp_class_config = load_yaml("sp_class_config.yaml")
        self.location_exceptions = load_yaml("location_exceptions.yaml")

    @property
    def aisle_distances(self) -> dict:
        return self.warehouse_setup['aisle_distances']
```

**Estimated Effort**: 1 day
**Protection Needed**: Configuration tests
**Risk**: LOW (backward compatible)

**Dependencies**: None

**Score Impact**: +0.1 points

---

### 📋 Priority 10: Command Pattern for Undo/Redo

**Status**: QUEUED (Nice to have)

**Current Problem**:
- No undo functionality in admin UI
- Changes are immediate and permanent
- Hard to experiment with settings

**Target Architecture**:
```python
class Command(ABC):
    """Abstract command"""

    @abstractmethod
    def execute(self): pass

    @abstractmethod
    def undo(self): pass

class UpdateLocationCommand(Command):
    """Command to update location"""

    def __init__(self, location_id: str, new_data: dict):
        self.location_id = location_id
        self.new_data = new_data
        self.old_data = None

    def execute(self):
        self.old_data = get_location(self.location_id)
        update_location(self.location_id, self.new_data)

    def undo(self):
        update_location(self.location_id, self.old_data)

class CommandHistory:
    """Command history for undo/redo"""

    def __init__(self):
        self.history = []
        self.current = -1
```

**Estimated Effort**: 2-3 days
**Protection Needed**: Command tests
**Risk**: MEDIUM (complex state management)

**Dependencies**: Priority 5 (Repository for state persistence)

**Score Impact**: +0.1 points

---

### 📋 Priority 11: Dependency Injection Container

**Status**: QUEUED (Advanced)

**Current Problem**:
- Hard-coded dependencies
- Hard to test (can't inject mocks)
- Tight coupling between classes

**Target Architecture**:
```python
class Container:
    """Dependency injection container"""

    def __init__(self):
        self._services = {}

    def register(self, service_type, implementation):
        self._services[service_type] = implementation

    def resolve(self, service_type):
        return self._services[service_type]

# Setup
container = Container()
container.register(DistanceMetric, WarehouseMetric())
container.register(WaveRepository, OracleWaveRepository())

# Usage
metric = container.resolve(DistanceMetric)
```

**Estimated Effort**: 2-3 days
**Protection Needed**: DI container tests
**Risk**: HIGH (changes architecture significantly)

**Dependencies**: Priorities 2-7 (all patterns implemented)

**Score Impact**: +0.1 points

---

### 📋 Priority 12: API Versioning & Backward Compatibility

**Status**: QUEUED (Advanced)

**Current Problem**:
- Breaking changes break production
- No API versioning
- Hard to evolve interfaces

**Target Architecture**:
```python
# Version 1 (current)
from liewood_wave_optimizer.api.v1 import optimize_wave

# Version 2 (new features)
from liewood_wave_optimizer.api.v2 import optimize_wave

class APIRouter:
    """Route requests to correct API version"""

    def route(self, version: str, method: str, *args):
        if version == "v1":
            return getattr(v1, method)(*args)
        elif version == "v2":
            return getattr(v2, method)(*args)
```

**Estimated Effort**: 1-2 days
**Protection Needed**: Compatibility tests
**Risk**: LOW (optional feature)

**Dependencies**: Priority 6 (Facade defines API)

**Score Impact**: +0.1 points

---

## Implementation Roadmap

### Phase 1: Foundation (Weeks 1-2) - Score: 7.5 → 8.5

**Status**: IN PROGRESS

- [x] Priority 1: Value Objects (DONE)
- [ ] Priority 2: Distance Matrix Builder Pattern
- [ ] Priority 3: Converter Service Layer

**Estimated Effort**: 4-6 days
**Score Impact**: +1.0 points (7.5 → 8.5)

### Phase 2: Patterns (Weeks 3-4) - Score: 8.5 → 9.0

- [ ] Priority 4: Factory Pattern
- [ ] Priority 5: Repository Pattern
- [ ] Priority 6: Facade Pattern
- [ ] Priority 7: Strategy Pattern (enhancement)

**Estimated Effort**: 6-8 days
**Score Impact**: +0.5 points (8.5 → 9.0)

### Phase 3: Advanced (Weeks 5-8) - Score: 9.0 → 9.5+ (Optional)

- [ ] Priority 8: Observer Pattern
- [ ] Priority 9: Singleton Pattern
- [ ] Priority 10: Command Pattern (nice to have)
- [ ] Priority 11: Dependency Injection (advanced)
- [ ] Priority 12: API Versioning (advanced)

**Estimated Effort**: 8-12 days
**Score Impact**: +0.5 points (9.0 → 9.5+)

---

## Success Criteria

### For 9/10 Score

**Must Complete**:
- ✅ Priority 1 (Value Objects) - DONE
- ⬜ Priority 2 (Distance Matrix) - READY
- ⬜ Priority 3 (Converters) - READY
- ⬜ Priority 4 (Factory)
- ⬜ Priority 5 (Repository)
- ⬜ Priority 6 (Facade)
- ⬜ Priority 7 (Strategy enhancement)

**Metrics**:
- Test coverage: 80%+ on all refactored modules ✅
- Code complexity: Reduced by 50% (God classes eliminated)
- Design patterns: 5-7 patterns implemented
- Documentation: All patterns documented
- Performance: No regression (maintain <30s conversion)

### For 9.5+/10 Score (Stretch)

**Additional**:
- Priority 8-12 (Advanced patterns)
- 90%+ test coverage
- Performance improvements (>20%)
- Comprehensive API documentation
- Automated performance testing

---

## Risk Management

### High-Risk Items

**Priority 2 & 3** (God class refactoring):
- **Risk**: Breaking critical production code
- **Mitigation**: 88% test coverage protecting ✅
- **Strategy**: Incremental refactoring, tests run after each step
- **Rollback**: Git branches, easy revert

**Priority 5** (Oracle DB):
- **Risk**: Database operations failure
- **Mitigation**: Integration tests, transaction management
- **Strategy**: Test with copy of production DB first

**Priority 11** (Dependency Injection):
- **Risk**: Major architecture change
- **Mitigation**: Do last, after all patterns stabilized
- **Strategy**: Optional feature, can skip for 9/10

### Medium-Risk Items

**Priority 4** (Factory):
- **Risk**: Wave creation logic changes
- **Mitigation**: Write tests first (80% target)

**Priority 8** (Observer):
- **Risk**: UI changes visible to users
- **Mitigation**: UI tests, user acceptance testing

### Low-Risk Items

**Priorities 6, 7, 9, 10, 12**:
- Mostly additive changes
- Backward compatible
- Can be incrementally adopted

---

## Current Status

### Completed ✅
- Priority 1: Value Objects (99% coverage, 23 tests)

### Ready to Start 🔄
- Priority 2: Distance Matrix (88% coverage protecting)
- Priority 3: Converters (88% coverage protecting)

### Queued 📋
- Priorities 4-12 (wait for 2 & 3)

### Protection Status 🛡️
- distance_matrix.py: 88% (131 tests) ✅
- converters.py: 88% (51 tests) ✅
- domain/models.py: 99% (23 tests) ✅
- Total: 182 tests protecting refactoring

---

## Next Steps (Tomorrow)

1. **Fix distance matrix permissions** (1 minute)
2. **Choose**: Start Priority 2 or Priority 3
3. **Follow**: `docs/processes/REFACTORING_SAFETY_CHECKLIST.md`
4. **Target**: Maintain 88%+ coverage during refactoring

---

*Roadmap created: 2025-11-17*
*Based on: Tech Lead Audit Session*
*Current Score: 7.5/10*
*Target Score: 9/10*
*Timeline: 2-3 months*
