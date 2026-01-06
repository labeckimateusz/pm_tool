# Specification: Phase 2 - OR-Tools VRP

**Task ID:** FEAT-006
**Version:** 1.0
**Author:** Gemini
**Status:** Draft
**Sprint:** 5
**Priority:** High

---

## 1. Business Objective (User Story)

*As a warehouse manager, I want to generate highly optimized picking waves using a VRP solver so that I can minimize picker travel distance and improve efficiency.*

### Context

This feature is the core of the optimization engine. It uses Google OR-Tools to solve the Vehicle Routing Problem for warehouse picking.

---

## 2. Acceptance Criteria (AC)

- [ ] **AC1:** Given a set of shipments and a distance matrix, when the VRP router is run, then a set of optimized waves is generated.
- [ ] **AC2:** The solution respects all constraints (capacity, time, etc.).
- [ ] **AC3:** The VRP solver is configurable (time limits, metaheuristics).
- [ ] **AC4:** All unit tests pass with > 80% coverage.
- [ ] **AC5:** Documentation is complete and up-to-date.

---

## 3. Data Model and Structures

### 3.1. Data Sources

**Source Type:** Internal (Distance matrix from `distance_matrix.py`)

---

## 4. Business Logic (Steps)

### 4.1. Main Flow

1. **Create OR-Tools Routing Model**
2. **Add Dimensions (Capacity, Time)**
3. **Set Solver Parameters**
4. **Solve the Model**
5. **Extract Solution**

---

## 5. Technical Implementation

### 5.1. File Structure

```
liewood_wave_optimizer/
├── optimization/
│   ├── phase2_vrp.py # Main implementation
└── tests/
    ├── test_phase2_vrp.py
```
