# Development Plan: Picker Optimization System

**Project:** Liewood Wave Optimizer
**Version:** 2.2
**Methodology:** Specification-Driven Development + Git Flow
**Last Updated:** 2025-11-25

---

## 1. Overview

This document outlines the development roadmap for the Picker Optimization System. We follow the **Specification-Driven Development** methodology as defined in [PROJECT_GUIDE.md](specifications/main/PROJECT_GUIDE.md).

### Core Principles

1. **Specification First**: Every feature begins with an approved specification
2. **Git Flow**: All development follows the branching model in [Git & GitHub Workflow Guide](specifications/main/Git%20&%20GitHub%20Workflow%20Guide.md)
3. **Incremental Development**: Baby steps with continuous testing and validation
4. **Documentation-as-Code**: All documentation is versioned and maintained alongside code

---

## 2. Sprint Overview

| Sprint | Focus Area | Duration | Status | Priority |
|--------|------------|----------|--------|----------|
| Sprint 0 | **Project Setup & Documentation** | 1 week | ✅ Complete | Critical |
| Sprint 1 | **Foundation & Data Loading** | 2 weeks | ✅ Complete | Critical |
| Sprint 2 | **Data Preprocessing & Validation** | 2 weeks | ✅ Complete | Critical |
| Sprint 3 | **Location Conversion & Distance Matrix** | 2 weeks | ✅ Complete | Critical |
| Sprint 3.5 | **Service Layer & Design Patterns** | 2 weeks | ✅ Complete | Critical |
| Sprint 4 | **Phase 1: Monotonic Algorithm** | 2 weeks | ✅ Complete | High |
| Sprint 5 | **Phase 2: OR-Tools VRP** | 3 weeks | ✅ Complete | High |
| Sprint 6 | **Policy & Facade Implementation** | 2 weeks | ✅ Complete | High |
| Sprint 7 | **Visualization Layer** | 2 weeks | 🔄 In Progress | Medium |
| Sprint 8 | **Streamlit UI** | 2 weeks | 🔄 In Progress | Medium |
| Sprint 9 | **Oracle Integration** | 2 weeks | 🔄 In Progress | High |
| Sprint 10 | **Export & Reporting** | 1 week | Planned | Low |

**Total Estimated Duration:** 20 weeks (~5 months)

---

## 3. Sprint Breakdown

### Sprint 0: Project Setup & Documentation ⚙️

**Goal:** Establish project structure, documentation standards, and development workflow

**Status:** ✅ Complete

**Deliverables:**
- [x] Project directory structure following spec kit approach
- [x] PROJECT_GUIDE.md with development methodology
- [x] Git Flow workflow documentation
- [x] DEVELOPMENT_PLAN.md (this document)
- [x] DATA_MODEL.md with Oracle schema (19 tables documented)
- [x] Feature specification template (FEATURE_TEMPLATE.md)
- [x] FEAT-003 Location Conversion specification
- [x] README.md with team roles and quick start guide
- [x] PROJECT_STATUS_REVIEW.md (code quality analysis)
- [x] config/sp_class_config.yaml (SP_CLASS definitions)

### Sprint 1: Foundation & Data Loading 🏗️

**Status:** ✅ Complete

**Deliverables:**
- `config/database.py` - OracleConnection class
- `config/settings.py` - Configuration management
- `data/loaders.py` - Data loading functions
- Unit tests for all loaders
- Sample CSV exports for offline testing

### Sprint 2: Data Preprocessing & Validation 🔍

**Status:** ✅ Complete

**Deliverables:**
- `data/preprocessors.py` - ShipmentPreprocessor class
- `data/validators.py` - Validation logic
- Aggregation functions
- Unit tests with edge cases

### Sprint 3: Location Conversion & Distance Matrix 📍

**Status:** ✅ Complete (Refactoring in Progress)

**Priority:** 🔴 Critical (blocks all optimization work)

**Deliverables:**
- `data/converters.py` - LocationConverter class (STABLE)
- `optimization/distance_matrix.py` - DistanceMatrixBuilder (STABLE)
- Visualization tools for debugging
- Comprehensive unit tests (88% coverage)

### Sprint 3.5: Service Layer & Design Patterns 🏗️

**Goal:** Refactor core logic into maintainable services using Design Patterns

**Status:** ✅ Complete (Nov 2025)

**Deliverables:**
- [x] **Factory Pattern**: `wave_factory.py` for centralized wave creation
- [x] **Repository Pattern**: `data/repositories/` for abstract data access
- [x] **Observer Pattern**: `events/` for system-wide event handling
- [x] **Facade Pattern**: `facade.py` for unified system entry point
- [x] **Strategy Pattern**: Enhanced `distance_metrics/`
- [x] **Builder Pattern**: `optimization/wave_builder.py`
- [x] **Singleton Pattern**: `config/config_manager.py`

**Key Achievements:**
- Architecture Score increased from 7.2 to 8.8/10
- Added ~224 tests protecting refactored code
- Unified API via Facade

### Sprint 4: Phase 1 - Monotonic Algorithm 🔢

**Goal:** Implement M. Dombek's monotonic sequential routing

**Status:** ✅ Complete

**Deliverables:**
- `optimization/phase1_monotonic.py` - MonotonicRouter class (v1)
- `optimization/metrics.py` - KPI calculation
- **Critical Fix (Nov 23):** POSADZKA (floor) backtracking logic fixed

### Sprint 5: Phase 2 - OR-Tools VRP 🚀

**Goal:** Implement Google OR-Tools VRP solver

**Status:** ✅ Complete

**Deliverables:**
- `optimization/phase2_vrp.py` - VRPRouter class
- `optimization/solver_config.py` - Solver configuration
- Hybrid distance calculation support

### Sprint 6: Policy & Facade Implementation 📋

**Goal:** Implement wave strategies and unified API

**Status:** ✅ Complete

**Deliverables:**
- `optimization/policy1_solver.py` (Separate Waves)
- `optimization/policy2_solver.py` (Consolidated Waves)
- `facade.py` - PickerOptimizationFacade (FEAT-012)

### Sprint 7: Visualization Layer 📊

**Status:** 🔄 In Progress

**Deliverables:**
- `visualization/warehouse_map.py` (Partial)
- `visualization/route_viz.py` (Partial)
- Interactive Plotly charts

### Sprint 8: Streamlit UI 🖥️

**Status:** 🔄 In Progress (Phase 2 Refactoring)

**Deliverables:**
- `app/admin_ui.py` - Validation UI (Active)
- `app/user_ui.py` - Main Optimizer UI (Active)
- Refactoring monolithic UI into tabs (Completed Nov 23)

### Sprint 9: Oracle Integration 🔗

**Status:** 🔄 In Progress

**Deliverables:**
- `integration/oracle_writer.py` (Basic implementation)
- `integration/oracle_reader.py`
- Connection pooling (Implemented in Repositories)

---

## 5. Current Focus: Visualization & UI (Sprint 7 & 8)

### Completed Tasks ✅
- [x] Core optimization engine (Sprints 1-6)
- [x] All major design patterns implemented
- [x] Distance matrix generation (100% coverage)
- [x] Admin UI for validation
- [x] Basic User UI for wave generation

### In Progress Tasks 🔄
- [ ] Enhance visualizations (Sprint 7)
- [ ] Polish User UI (Sprint 8)
- [ ] Finalize Oracle writing logic (Sprint 9)

---

## 6. Risk Management

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| Location conversion complexity | High | Medium | Dedicate full Sprint 3, create simple validation UI |
| OR-Tools performance issues | Medium | Low | Implement timeout and fallback to Phase 1 |
| Oracle connection issues in prod | High | Low | Extensive testing in QTEST3, retry mechanism |
| Data quality issues | Medium | Medium | Strong validation in Sprint 2 |
| Scope creep | Medium | High | Strict adherence to spec-first methodology |

---

## 7. Definition of Done

A sprint is considered **complete** when:

1. **All deliverables implemented** and pushed to `develop` branch
2. **Specifications marked as `[Implemented]`** in status field
3. **All unit tests pass** with > 80% coverage
4. **Code reviewed** and approved via Pull Request
5. **Documentation updated** (API docs, user guides)
6. **Demo completed** with stakeholders
7. **No critical bugs** remaining

---

## 8. Team Roles

| Role | Responsibility | Agent |
|------|----------------|-------|
| **Specification Author** | Write and maintain `.md` specifications | P42 (Gemini CLI) |
| **Code Implementer** | Translate specs to code | Claude Code |
| **Code Reviewer** | Audit code against specs | P42 (Gemini CLI) |
| **Product Owner** | Define business requirements | Mateusz Łabęcki |
| **End User** | UAT and feedback | Logwin Warehouse Team |

---

## 9. Next Steps

1. **Complete Sprint 0** (this week)
   - Finish DATA_MODEL.md
   - Write FEAT-001, FEAT-002, FEAT-003 specifications
   - Update README.md

2. **Setup Git Flow** (this week)
   ```bash
   git checkout -b develop
   git push -u origin develop
   ```

3. **Begin Sprint 1** (next week)
   - Open feature branch: `feature/data-loading`
   - Implement according to FEAT-001 specification
   - Open PR to `develop` when complete

---

## 10. References

- [PROJECT_GUIDE.md](specifications/main/PROJECT_GUIDE.md) - Development methodology
- [Git & GitHub Workflow Guide](specifications/main/Git%20&%20GitHub%20Workflow%20Guide.md) - Branching strategy
- [Picker Optimization Specification](specifications/main/picker_optimization_specification.md) - Full technical spec
- [DATA_MODEL.md](DATA_MODEL.md) - Database schema (to be created)

---

**Document Version:** 1.0
**Last Updated:** 2025-10-16
**Status:** ✅ Ready for Review
