# Service Layer Migration Guide

**Version:** 1.0
**Date:** 2025-11-25
**Status:** Active

---

## 1. Strategic Overview

The Picker Optimization System is transitioning from a monolithic script-based architecture to a modular **Service-Oriented Architecture (SOA)** using established Design Patterns. This migration improves testability, maintainability, and scalability.

### Core Design Patterns
1.  **Facade Pattern**: Unified entry point (`facade.py`) hiding subsystem complexity.
2.  **Service Layer**: Business logic encapsulated in stateless services (e.g., `WavePlanningService`).
3.  **Repository Pattern**: Abstracted data access (`data/repositories/`).
4.  **Factory Pattern**: Centralized object creation (`wave_factory.py`).
5.  **Strategy Pattern**: Interchangeable algorithms (`distance_metrics/`).

---

## 2. Module Status Matrix

| Module | Role | Pattern | Status | Refactoring Strategy |
| :--- | :--- | :--- | :--- | :--- |
| **`facade.py`** | API Entry Point | **Facade** | ✅ **STABLE** | Orchestrates all other services. New features must be exposed here. |
| **`wave_planning_service.py`** | Core Logic | **Service** | ✅ **STABLE** | Encapsulates all wave generation logic. Replaces raw script logic. |
| **`converters.py`** | Data Transformation | **Service** | ✅ **STABLE** | Refactored into stateless methods. |
| **`distance_matrix.py`** | Optimization | **Service** | ✅ **STABLE** | Uses Strategy pattern for metrics (WarehouseMetric). |
| **`wave_factory.py`** | Object Creation | **Factory** | ✅ **STABLE** | Sole responsibility for creating Wave objects. |
| **`data/repositories/`** | Data Access | **Repository** | ✅ **STABLE** | Abstracts Oracle/CSV access. |
| **`oracle_integration.py`** | Legacy DB Access | *Script* | ⚠️ **LEGACY** | **Target for Migration.** Logic should move to `data/repositories`. |
| **`app/user_ui.py`** | UI Layer | *Monolith* | 🔄 **IN PROGRESS** | Breaking down into `app/ui/tabs/` components. |

---

## 3. Refactoring Strategies

### Priority 2: Distance Matrix (Completed)
*   **Goal**: Decouple calculation logic from data storage.
*   **Implementation**: Created `DistanceCalculator` (logic) and `MatrixPersistence` (IO).
*   **Outcome**: 30x performance speedup via caching; 88% test coverage.

### Priority 3: Converters (Completed)
*   **Goal**: Make location parsing robust and stateless.
*   **Implementation**: `LocationConverter` is now a pure service.
*   **Outcome**: Handles complex edge cases (Row 3, Half-pallets) reliably.

### Priority 5: Data Access (Completed)
*   **Goal**: Remove direct SQL queries from business logic.
*   **Implementation**: `ShipmentRepository` and `LocationRepository` interfaces.
*   **Outcome**: Business logic is testable without a live Oracle connection (using InMemory implementations).

---

## 4. Migration Playbook (Future Refactorings)

Use this checklist when refactoring legacy modules (e.g., `oracle_integration.py`, `user_ui.py`).

### Phase 1: Analysis
1.  [ ] **Identify Responsibilities**: List all things the module does.
2.  [ ] **Audit Dependencies**: What does it call? Who calls it?
3.  [ ] **Select Pattern**: Choose the right Design Pattern (Service, Repository, Factory).

### Phase 2: Implementation (Parallel)
1.  [ ] **Create Interface**: Define the new API contract.
2.  [ ] **Implement Service**: Write the new class structure alongside the old one.
3.  [ ] **Write Tests**: Target 80%+ coverage for the new service.

### Phase 3: Strangler Fig Migration
1.  [ ] **Redirect Calls**: Slowly point consuming code to use the new Service instead of the legacy code.
2.  [ ] **Verify Behavior**: Ensure inputs/outputs match exactly.
3.  [ ] **Deprecate**: Mark old functions with `@deprecated` warning.
4.  [ ] **Delete**: Remove legacy code after 1 sprint of stability.

---

## 5. Critical Rules

1.  **No Business Logic in UI**: `app/` files should only handle display and user input. All logic goes to `services/`.
2.  **No SQL in Services**: Services ask Repositories for data; they never write SQL.
3.  **Facade is King**: External scripts and notebooks should only import `facade.py`, not internal sub-modules.
