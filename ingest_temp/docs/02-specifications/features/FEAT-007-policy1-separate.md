# Specification: Policy 1 - Separate Waves

**Task ID:** FEAT-007
**Version:** 1.0
**Author:** Gemini
**Status:** Draft
**Sprint:** 6
**Priority:** High

---

## 1. Business Objective (User Story)

*As a warehouse manager, I want to create separate picking waves for B2B and B2C orders so that I can manage them according to their specific requirements.*

### Context

This feature implements a business policy that separates different types of orders into different waves. This can be useful for operational reasons, such as using different picking processes for B2B and B2C.

---

## 2. Acceptance Criteria (AC)

- [ ] **AC1:** Given a mix of B2B and B2C shipments, when the Policy 1 solver is run, then B2B and B2C shipments are never mixed in the same wave.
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

1. **Filter Shipments by Type (B2B/B2C)**
2. **Run Optimization for Each Type Separately**
3. **Combine Results**

---

## 5. Technical Implementation

### 5.1. File Structure

```
liewood_wave_optimizer/
├── optimization/
│   ├── policy1_solver.py # Main implementation
└── tests/
    ├── test_policy1_solver.py
```
