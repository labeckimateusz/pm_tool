# Specification: Policy 2 - Consolidated Waves

**Task ID:** FEAT-008
**Version:** 1.0
**Author:** Gemini
**Status:** Draft
**Sprint:** 6
**Priority:** High

---

## 1. Business Objective (User Story)

*As a warehouse manager, I want to create consolidated picking waves with a mix of B2B and B2C orders so that I can maximize picking efficiency.*

### Context

This feature implements a business policy that allows mixing different types of orders in the same wave. This can lead to better optimization results by providing the solver with more flexibility.

---

## 2. Acceptance Criteria (AC)

- [ ] **AC1:** Given a mix of B2B and B2C shipments, when the Policy 2 solver is run, then B2B and B2C shipments can be mixed in the same wave.
- [ ] **AC2:** The solver uses the appropriate optimization phase (monotonic or VRP) as configured.
- [ ] **AC3:** All unit tests pass with > 80% coverage.
- [ ] **AC4:** Documentation is complete and up-to-date.

---

## 3. Data Model and Structures

### 3.1. Data Sources

**Source Type:** Internal (Results from `phase1_monotonic.py` or `phase2_vrp.py`)

---

## 4. Business Logic (Steps)

### 4.1. Main Flow

1. **Run Optimization on All Shipments Together**
2. **Return Consolidated Waves**

---

## 5. Technical Implementation

### 5.1. File Structure

```
liewood_wave_optimizer/
├── optimization/
│   ├── policy2_solver.py # Main implementation
└── tests/
    ├── test_policy2_solver.py
```
