# Agent Task Assignments - Architecture Reorganization

## Overview

**Project**: Liewood Wave Optimizer Architecture Reorganization
**Timeline**: 8 weeks (3 phases)
**Agents Involved**: 5 specialized agents + Tech Lead coordination

---

## Phase 1: UI Decomposition (Week 1-2)

### @simplify Agent Tasks

**Primary Role**: Lead UI decomposition and component extraction

#### Task 1.1: Extract Reusable UI Components (Day 1-2)
**Priority**: CRITICAL
**Effort**: 2 days

**Deliverables**:
- `ui/components/data_loader.py` (150 lines)
- `ui/components/statistics_display.py` (120 lines)
- `ui/components/export_controls.py` (100 lines)
- `ui/components/wave_visualizer.py` (300 lines)

**Acceptance Criteria**:
- ✅ Each component works in isolation
- ✅ Components have clear, single responsibilities
- ✅ All components have docstrings
- ✅ No dependencies between components
- ✅ Basic unit tests for each component

**Hand-off FROM**:
- @tech-lead: Architectural approval for component structure

**Hand-off TO**:
- @code-review: Review component code quality (Day 2 EOD)
- @test-agent: Create unit tests for components (Day 3)

**Files to Create**:
```
app/ui/components/
├── __init__.py
├── data_loader.py
├── statistics_display.py
├── export_controls.py
└── wave_visualizer.py
```

---

#### Task 1.2: Extract Tab Components (Day 3-5)
**Priority**: CRITICAL
**Effort**: 3 days

**Deliverables**:
- `ui/tabs/wave_creation_tab.py` (200 lines)
- `ui/tabs/wave_review_tab.py` (180 lines)
- `ui/tabs/configuration_tab.py` (150 lines)
- `ui/tabs/validation_tab.py` (150 lines)

**Acceptance Criteria**:
- ✅ Each tab uses reusable components
- ✅ No duplication across tabs
- ✅ Session state centralized in `ui/state/session_state.py`
- ✅ Tabs work independently
- ✅ All tabs tested with mock data

**Hand-off FROM**:
- @code-review: Approved component implementations (Day 2)

**Hand-off TO**:
- @tech-lead: Integration review (Day 5 EOD)
- @test-agent: Tab integration tests (Day 6)

**Files to Create**:
```
app/ui/tabs/
├── __init__.py
├── wave_creation_tab.py
├── wave_review_tab.py
├── configuration_tab.py
└── validation_tab.py

app/ui/state/
├── __init__.py
└── session_state.py
```

---

#### Task 1.3: Simplify Main Entry Point (Day 8)
**Priority**: HIGH
**Effort**: 1 day

**Deliverables**:
- Refactored `admin_ui.py` (target: <100 lines)
- Tab orchestration logic
- Clean entry point

**Acceptance Criteria**:
- ✅ admin_ui.py reduced from 4373 → <100 lines (98% reduction)
- ✅ No business logic in main file
- ✅ All tabs imported and orchestrated
- ✅ Application works end-to-end
- ✅ No regressions (user testing)

**Hand-off FROM**:
- @code-review: Service layer approved (Day 7)

**Hand-off TO**:
- @test-agent: Full UI integration testing (Day 9)
- @ux-review: User acceptance testing (Day 9)

---

### @code-review Agent Tasks

**Primary Role**: Code quality validation and service layer design

#### Task 1.4: Review Component Code Quality (Day 2)
**Priority**: HIGH
**Effort**: 4 hours

**Deliverables**:
- Code review report for 4 components
- Suggested improvements
- Approval or feedback

**Acceptance Criteria**:
- ✅ Components follow Python best practices
- ✅ No code duplication
- ✅ Clear separation of concerns
- ✅ Docstrings complete and accurate
- ✅ No anti-patterns (God objects, tight coupling)

**Hand-off FROM**:
- @simplify: Component implementations (Day 2 EOD)

**Hand-off TO**:
- @simplify: Feedback for improvements (Day 3 AM)

---

#### Task 1.5: Design and Implement Service Layer (Day 6-7)
**Priority**: CRITICAL
**Effort**: 2 days

**Deliverables**:
- `services/wave_service.py` (150 lines)
- `services/export_service.py` (100 lines)
- `services/validation_service.py` (80 lines)
- Service layer documentation

**Acceptance Criteria**:
- ✅ Services have single, clear responsibilities
- ✅ Services are testable (mockable dependencies)
- ✅ No business logic in UI layer
- ✅ All services have comprehensive docstrings
- ✅ Service interfaces are stable (won't change frequently)

**Hand-off FROM**:
- @simplify: Tab components completed (Day 5)
- @tech-lead: Service layer architecture (Day 6 AM)

**Hand-off TO**:
- @simplify: Services for integration into tabs (Day 7 EOD)
- @test-agent: Service layer tests (Day 8)

**Files to Create**:
```
app/services/
├── __init__.py
├── wave_service.py
├── export_service.py
└── validation_service.py
```

---

### @test-agent Agent Tasks

**Primary Role**: Test suite creation and validation

#### Task 1.6: Create Component Unit Tests (Day 3)
**Priority**: HIGH
**Effort**: 1 day

**Deliverables**:
- `tests/ui/components/test_data_loader.py`
- `tests/ui/components/test_statistics_display.py`
- `tests/ui/components/test_export_controls.py`
- `tests/ui/components/test_wave_visualizer.py`

**Acceptance Criteria**:
- ✅ Each component has 5+ unit tests
- ✅ Tests cover happy path and edge cases
- ✅ All tests pass
- ✅ Code coverage >80% for components
- ✅ Tests use mocks (no real data dependencies)

**Hand-off FROM**:
- @simplify: Component implementations (Day 2)
- @code-review: Component approval (Day 2)

**Hand-off TO**:
- @tech-lead: Test coverage report (Day 3 EOD)

**Files to Create**:
```
tests/ui/components/
├── __init__.py
├── test_data_loader.py
├── test_statistics_display.py
├── test_export_controls.py
└── test_wave_visualizer.py
```

---

#### Task 1.7: Create Tab Integration Tests (Day 6)
**Priority**: HIGH
**Effort**: 1 day

**Deliverables**:
- `tests/ui/tabs/test_wave_creation_tab.py`
- `tests/ui/tabs/test_wave_review_tab.py`
- `tests/ui/tabs/test_configuration_tab.py`
- `tests/ui/tabs/test_validation_tab.py`

**Acceptance Criteria**:
- ✅ Each tab has 3+ integration tests
- ✅ Tests verify tab-component interactions
- ✅ Session state tested
- ✅ All tests pass
- ✅ Code coverage >70% for tabs

**Hand-off FROM**:
- @simplify: Tab implementations (Day 5)

**Hand-off TO**:
- @tech-lead: Integration test report (Day 6 EOD)

---

#### Task 1.8: Full UI Integration Testing (Day 9-10)
**Priority**: CRITICAL
**Effort**: 2 days

**Deliverables**:
- `tests/ui/test_admin_ui_integration.py`
- `tests/ui/test_end_to_end_workflow.py`
- Test execution report
- Regression test report

**Acceptance Criteria**:
- ✅ All 75+ existing tests still pass
- ✅ 20+ new UI tests pass
- ✅ No regressions detected
- ✅ End-to-end workflows validated
- ✅ Performance benchmarks run (no degradation)

**Hand-off FROM**:
- @simplify: Refactored admin_ui.py (Day 8)
- @code-review: Service layer (Day 7)

**Hand-off TO**:
- @tech-lead: Final approval for merge (Day 10 EOD)

---

### @ux-review Agent Tasks

**Primary Role**: User experience validation

#### Task 1.9: User Acceptance Testing (Day 9)
**Priority**: MEDIUM
**Effort**: 4 hours

**Deliverables**:
- UAT test plan
- UAT execution report
- UX improvement recommendations

**Acceptance Criteria**:
- ✅ Tablet mode tested on 10" device
- ✅ Auto-visualize feature validated
- ✅ Workflow efficiency measured (clicks, time)
- ✅ No usability regressions
- ✅ User feedback collected

**Hand-off FROM**:
- @simplify: Refactored UI (Day 8)
- @test-agent: All tests passing (Day 9 AM)

**Hand-off TO**:
- @tech-lead: UX validation report (Day 9 EOD)

---

### @tech-lead Agent Tasks

**Primary Role**: Architecture oversight and final approval

#### Task 1.10: Component Structure Approval (Day 1 AM)
**Priority**: CRITICAL
**Effort**: 2 hours

**Deliverables**:
- Approved component architecture
- Component responsibility matrix
- Component interaction diagram

**Acceptance Criteria**:
- ✅ Component boundaries clear
- ✅ No circular dependencies
- ✅ Reusability maximized
- ✅ Architecture aligns with project goals

**Hand-off TO**:
- @simplify: Start component extraction (Day 1 PM)

---

#### Task 1.11: Service Layer Architecture (Day 6 AM)
**Priority**: CRITICAL
**Effort**: 2 hours

**Deliverables**:
- Service layer design document
- Service interface definitions
- Service interaction diagram

**Acceptance Criteria**:
- ✅ Services have clear, single responsibilities
- ✅ Dependencies minimized
- ✅ Testability ensured
- ✅ Future Oracle integration considered

**Hand-off TO**:
- @code-review: Implement service layer (Day 6 PM)

---

#### Task 1.12: Final Integration Review (Day 10)
**Priority**: CRITICAL
**Effort**: 4 hours

**Deliverables**:
- Architecture review report
- Code quality assessment
- Merge approval or feedback

**Acceptance Criteria**:
- ✅ All tests pass (75 existing + 20 new)
- ✅ Code quality maintained
- ✅ Performance no worse than before
- ✅ No regressions
- ✅ Architecture goals achieved

**Hand-off FROM**:
- @test-agent: Test report (Day 10 AM)
- @ux-review: UAT report (Day 9)

**Hand-off TO**:
- **MERGE APPROVAL** or **REWORK REQUEST**

---

## Phase 2: Repository Pattern (Week 3-4)

### @tech-lead Agent Tasks

#### Task 2.1: Repository Interface Design (Day 11-12)
**Priority**: CRITICAL
**Effort**: 2 days

**Deliverables**:
- `src/liewood_wave_optimizer/data/repositories/base_repository.py`
- Repository pattern documentation
- Interface contracts

**Acceptance Criteria**:
- ✅ Abstract base class defined
- ✅ CRUD operations specified
- ✅ Transaction management defined
- ✅ Oracle and DataFrame implementations possible

**Hand-off TO**:
- @code-review: Implement DataFrame repositories (Day 13)
- @database-review: Design Oracle repositories (Day 15)

**Files to Create**:
```
src/liewood_wave_optimizer/data/repositories/
├── __init__.py
├── base_repository.py
└── README.md (architecture docs)
```

---

### @code-review Agent Tasks

#### Task 2.2: Implement DataFrame Repositories (Day 13-14)
**Priority**: CRITICAL
**Effort**: 2 days

**Deliverables**:
- `shipment_repository.py` (DataFrame-based)
- `item_repository.py` (DataFrame-based)
- `location_repository.py` (DataFrame-based)
- Repository unit tests

**Acceptance Criteria**:
- ✅ Implements base repository interface
- ✅ Backward compatible with existing code
- ✅ CRUD operations work correctly
- ✅ Unit tests pass (20+ tests)
- ✅ Performance no worse than direct DataFrame

**Hand-off FROM**:
- @tech-lead: Repository interfaces (Day 12)

**Hand-off TO**:
- @simplify: Refactor existing code to use repos (Day 19)

**Files to Create**:
```
src/liewood_wave_optimizer/data/repositories/
├── shipment_repository.py
├── item_repository.py
└── location_repository.py

tests/data/repositories/
├── test_shipment_repository.py
├── test_item_repository.py
└── test_location_repository.py
```

---

### @database-review Agent Tasks

**Primary Role**: Oracle integration design and implementation

#### Task 2.3: Oracle Connection Pool (Day 15-16)
**Priority**: CRITICAL
**Effort**: 2 days

**Deliverables**:
- `oracle/connection_pool.py`
- Connection pool configuration
- Connection pool tests (with Docker Oracle)

**Acceptance Criteria**:
- ✅ Thread-safe connection pooling
- ✅ Configurable min/max connections
- ✅ Timeout and retry logic
- ✅ Connection leak detection
- ✅ Integration tests pass

**Hand-off FROM**:
- @tech-lead: Repository interfaces (Day 12)

**Hand-off TO**:
- @database-review (self): Oracle repository implementation (Day 17)

**Files to Create**:
```
src/liewood_wave_optimizer/data/repositories/oracle/
├── __init__.py
├── connection_pool.py
└── config.py

tests/integration/oracle/
├── __init__.py
├── test_connection_pool.py
└── docker-compose.yml (Oracle test DB)
```

---

#### Task 2.4: Implement Oracle Repositories (Day 17-18)
**Priority**: HIGH
**Effort**: 2 days

**Deliverables**:
- `oracle/oracle_shipment_repo.py`
- `oracle/oracle_wave_repo.py`
- Oracle integration tests
- Transaction rollback tests

**Acceptance Criteria**:
- ✅ Implements base repository interface
- ✅ CRUD operations work with Oracle
- ✅ Transaction management (commit/rollback)
- ✅ SQL injection prevention (parameterized queries)
- ✅ Integration tests pass with test DB

**Hand-off FROM**:
- @database-review (self): Connection pool (Day 16)

**Hand-off TO**:
- @security-review: Security validation (Day 19)
- @simplify: Integration into codebase (Day 19)

**Files to Create**:
```
src/liewood_wave_optimizer/data/repositories/oracle/
├── oracle_shipment_repo.py
└── oracle_wave_repo.py

tests/integration/oracle/
├── test_oracle_shipment_repo.py
├── test_oracle_wave_repo.py
└── test_transactions.py
```

---

### @security-review Agent Tasks

#### Task 2.5: Security Review - Oracle Integration (Day 19)
**Priority**: HIGH
**Effort**: 4 hours

**Deliverables**:
- Security review report
- SQL injection test results
- Credential management validation
- Approval or feedback

**Acceptance Criteria**:
- ✅ No SQL injection vulnerabilities
- ✅ Credentials managed securely (.env)
- ✅ Connection strings validated
- ✅ Transaction boundaries secure
- ✅ No sensitive data in logs

**Hand-off FROM**:
- @database-review: Oracle repositories (Day 18)

**Hand-off TO**:
- @tech-lead: Security approval (Day 19 EOD)

---

### @simplify Agent Tasks

#### Task 2.6: Refactor Existing Code to Use Repositories (Day 19-20)
**Priority**: HIGH
**Effort**: 2 days

**Deliverables**:
- Updated `loaders.py` (uses repositories)
- Updated `wave_planning_service.py` (uses repositories)
- Updated UI components (uses repositories)
- Refactoring tests

**Acceptance Criteria**:
- ✅ All code uses repository pattern
- ✅ No direct DataFrame manipulation in business logic
- ✅ Backward compatibility maintained
- ✅ All tests pass (existing + new)
- ✅ Code is simpler, not more complex

**Hand-off FROM**:
- @code-review: DataFrame repositories (Day 14)
- @database-review: Oracle repositories (Day 18)
- @security-review: Security approval (Day 19)

**Hand-off TO**:
- @tech-lead: Final repository pattern review (Day 20 EOD)

---

## Phase 3: Integration Tests (Week 5-8)

### @test-agent Agent Tasks

**Primary Role**: Integration test suite development

#### Task 3.1: Oracle Integration Tests (Week 5)
**Priority**: CRITICAL
**Effort**: 5 days

**Deliverables**:
- `tests/integration/oracle/test_connection.py`
- `tests/integration/oracle/test_crud_operations.py`
- `tests/integration/oracle/test_transactions.py`
- `tests/integration/oracle/test_error_handling.py`
- Docker Oracle test environment

**Acceptance Criteria**:
- ✅ Oracle test DB in Docker
- ✅ Connection tests pass
- ✅ CRUD tests pass
- ✅ Transaction rollback tests pass
- ✅ Error handling tests pass
- ✅ Tests repeatable (transaction cleanup)

**Hand-off FROM**:
- @database-review: Oracle repositories (Week 4)

**Hand-off TO**:
- @tech-lead: Integration test report (Week 5 EOD)

---

#### Task 3.2: File I/O Integration Tests (Week 6)
**Priority**: HIGH
**Effort**: 5 days

**Deliverables**:
- `tests/integration/test_file_loading.py`
- `tests/integration/test_data_enrichment.py`
- `tests/integration/test_export.py`
- Test data fixtures

**Acceptance Criteria**:
- ✅ Excel parsing tests pass
- ✅ Data enrichment tests pass
- ✅ CSV export tests pass
- ✅ All file formats tested
- ✅ Edge cases covered (empty files, malformed data)

**Hand-off TO**:
- @tech-lead: File I/O test report (Week 6 EOD)

---

#### Task 3.3: End-to-End Workflow Tests (Week 7)
**Priority**: HIGH
**Effort**: 5 days

**Deliverables**:
- `tests/e2e/test_b2c_wave_creation.py`
- `tests/e2e/test_b2b_wave_creation.py`
- `tests/e2e/test_wave_export.py`
- `tests/e2e/test_ui_workflow.py` (Streamlit)

**Acceptance Criteria**:
- ✅ Full B2C workflow tested
- ✅ Full B2B workflow tested
- ✅ Export workflow tested
- ✅ UI workflow tested (Streamlit)
- ✅ All tests pass

**Hand-off TO**:
- @tech-lead: E2E test report (Week 7 EOD)

---

#### Task 3.4: Performance Benchmarks with Assertions (Week 8)
**Priority**: MEDIUM
**Effort**: 5 days

**Deliverables**:
- `tests/performance/test_benchmarks.py`
- Performance regression detection
- CI integration

**Acceptance Criteria**:
- ✅ Wave creation <30s assertion
- ✅ Distance matrix <10s assertion
- ✅ Memory usage <500MB assertion
- ✅ Performance regression detection in CI
- ✅ Benchmark reports generated

**Hand-off TO**:
- @tech-lead: Performance test report (Week 8 EOD)

---

## Agent Coordination Protocol

### Daily Standup (Async)

Each agent updates progress daily:

**Template**:
```
Agent: @simplify
Date: 2025-11-23
Status: ON TRACK | BLOCKED | AT RISK

Yesterday:
- Completed: [task]
- In Progress: [task]

Today:
- Plan: [task]
- Blockers: [if any]

Hand-offs Needed:
- TO @code-review: [deliverable] by [time]
- FROM @tech-lead: [approval/input] needed
```

---

### Weekly Review (Synchronous)

**Every Friday EOD**:
- @tech-lead: Review week progress
- All agents: Report blockers
- Adjust next week plan if needed

---

### Hand-off Protocol

When handing off work:

1. **Notify**: Tag agent in task update
2. **Document**: Deliverable location, acceptance criteria
3. **Context**: Link to relevant docs, decisions
4. **Timeline**: When feedback/work needed by

**Example**:
```
@code-review: Component implementations ready for review

Location: app/ui/components/*.py (4 files)
Acceptance Criteria: See Task 1.4
Context: UI_REORGANIZATION_PLAN.md
Timeline: Need feedback by EOD Day 2

Specific Questions:
1. Is StatisticsDisplay component too large?
2. Should we split WaveVisualizer further?
```

---

## Summary

**Total Agent Tasks**: 21 tasks across 5 agents + tech lead

**Agent Workload**:
- @simplify: 4 tasks (8 days total)
- @code-review: 3 tasks (4 days total)
- @test-agent: 7 tasks (20 days total) ← Highest workload
- @database-review: 2 tasks (4 days total)
- @security-review: 1 task (0.5 days)
- @ux-review: 1 task (0.5 days)
- @tech-lead: 3 tasks (2 days) + coordination

**Critical Path**:
Phase 1 Day 1-2 → Day 3-5 → Day 6-7 → Day 8 → Day 9-10
All tasks on critical path must complete on time.

**Dependencies**:
- Phase 2 DEPENDS ON Phase 1 completion
- Phase 3 DEPENDS ON Phase 2 completion
- Oracle integration (Phase 2) can proceed in parallel with integration tests (Phase 3 Week 6-8)

---

**All agents: Please confirm task assignments and raise concerns ASAP.**
