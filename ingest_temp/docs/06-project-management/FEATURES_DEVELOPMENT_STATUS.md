# Features Development Status & Testing Guide

**For:** User / QA Team
**Date:** 2025-11-25

---

## 🟢 Ready for Testing (STABLE)

These features are complete. Please test them aggressively.

### 1. Wave Planning Algorithms
*   **What to Test:** Generate waves using V1 (Monotonic) and V2c (Distance).
*   **Where:** `app/user_ui.py` -> "Wave Creation" tab.
*   **Verify:**
    *   Do B2C waves respect the 20-shipment limit?
    *   Do B2B waves respect the 1000kg limit?
    *   **Critical:** Check "Floor" (POSADZKA) locations. Are they visited in logical order?

### 2. Location Conversion
*   **What to Test:** Upload a raw "Miejsca Zbiorkowe" file.
*   **Where:** `app/admin_ui.py` -> "Location Converter" tab.
*   **Verify:**
    *   Does `WW1-03-A-085` convert correctly? (Row 3 edge case)
    *   Are blocked locations (hydrants) correctly identified?

### 3. Distance Matrix
*   **What to Test:** Route calculation accuracy.
*   **Where:** `app/admin_ui.py` -> "Distance Calculator".
*   **Verify:**
    *   Pick two locations in the same aisle. Is the distance ~0-5m?
    *   Pick locations in adjacent aisles. Does the path go through the front/back cross-aisle correctly?

---

## 🟡 In Progress (Review Only)

These features work but are subject to change. Give feedback on design/usability.

### 1. Interactive Warehouse Map
*   **Status:** Prototype.
*   **Feedback Needed:** Is the color coding clear? Is the zoom level appropriate?

### 2. Oracle Database Integration
*   **Status:** Read-Only works. Write-Back is mocked.
*   **Feedback Needed:** Verify the data pulled from WMS matches your expectation.

---

## 🔴 Do Not Test (Under Construction)

*   **Export to PDF**: The report generator is currently being rewritten.
*   **Advanced Config Editor**: Please use the YAML files directly for now.
