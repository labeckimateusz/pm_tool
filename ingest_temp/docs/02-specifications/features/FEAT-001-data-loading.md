# Specification: Data Loading from Oracle

**Task ID:** FEAT-001
**Version:** 1.0
**Author:** Gemini
**Status:** Draft
**Sprint:** 1
**Priority:** Critical

---

## 1. Business Objective (User Story)

*As a developer, I want to load all necessary data from the Oracle database so that I can use it in the optimization process.*

### Context

This feature is the foundation for the entire application. It provides the necessary data for all subsequent processing and optimization steps.

---

## 2. Acceptance Criteria (AC)

- [ ] **AC1:** Given a valid database connection, when `fetch_shipments` is called, then a list of shipments is returned.
- [ ] **AC2:** Given a valid database connection, when `fetch_stock` is called, then a list of stock items is returned.
- [ ] **AC3:** Given a valid database connection, when `fetch_location_classes` is called, then a list of location classes is returned.
- [ ] **AC4:** All unit tests pass with > 80% coverage.
- [ ] **AC5:** Documentation is complete and up-to-date.

---

## 3. Data Model and Structures

### 3.1. Data Sources

**Source Type:** Oracle SQL
**Schema:** `qguaradm`

---

## 4. Business Logic (Steps)

### 4.1. Main Flow

1. **Connect to Oracle Database**
2. **Execute SQL Queries**
3. **Return Data as Pandas DataFrames**

---

## 5. Technical Implementation

### 5.1. File Structure

```
liewood_wave_optimizer/
├── data/
│   ├── loaders.py       # Main implementation
└── tests/
    ├── test_loaders.py
```
