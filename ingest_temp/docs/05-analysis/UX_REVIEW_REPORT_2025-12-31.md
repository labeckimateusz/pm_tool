# UX Review Report - 2025-12-31

**Reviewer:** Tech Lead & UX Agent
**Date:** 2025-12-31
**Subject:** Layout Constraints & Visibility Issues

## 1. Problem Identification

Based on user feedback and screenshot analysis, two critical issues have been identified:

### A. "Fill More Space" (Layout Constraint)
*   **Observation:** The application content is centered and restricted to a maximum width of approx. 1280px (`max-w-7xl`). On larger screens (1920x1080+), this leaves significant unused whitespace on the sides (`mx-auto`).
*   **Impact:** Data-heavy tables (e.g., Benchmark Results, Wave Results) are cramped, causing horizontal scrolling or column hiding.
*   **Root Cause:** `app/ui/layouts.py` uses `max-w-7xl mx-auto` class on the main content container.

### B. "Cannot See Anything" (Visibility/Contrast)
*   **Observation:** Input fields, dropdowns, or content "fillings" are invisible or indistinguishable.
*   **Hypothesis:** **Dark Mode Contrast Failure**.
    *   In Dark Mode, text turns white (global setting).
    *   If `ui.card()` backgrounds remain white (or near-white) due to missing dark mode classes, the result is **White Text on White Background**.
    *   Alternatively, input borders might be invisible.
*   **Affected Areas:** Warehouse Setup, Wave Planning Config, Settings.

## 2. Remediation Plan

### Fix 1: Expand Layout Width
*   **Action:** Modify `app/ui/layouts.py`.
*   **Change:** Remove `max-w-7xl`. Replace with `w-full max-w-full`.
*   **Result:** Application will utilize 100% of the viewport width, giving tables breathing room.

### Fix 2: Enhance Dark Mode Contrast
*   **Action:** Enforce dark backgrounds on Cards in Dark Mode.
*   **Technique:**
    *   Since NiceGUI's `ui.dark_mode()` *should* handle this but might be failing on specific Quasar components, we will add specific utility classes to `ui.card()` elements or apply a global style fix.
    *   We will verify `ui.card()` usage in `app/ui/pages/` and ensure they inherit the correct background color (e.g., `dark:bg-grey-9`).

## 3. Menus Affected
*   **Wave Planning** (`app/ui/pages/wave_page.py`)
*   **Warehouse Setup** (`app/ui/pages/warehouse_page.py`)
*   **Settings** (`app/ui/pages/settings_page.py`)
*   **Benchmarks** (AgGrid tables)

## 4. Next Steps
1.  Apply layout width fix immediately.
2.  Review card styling to ensure dark mode compatibility.
