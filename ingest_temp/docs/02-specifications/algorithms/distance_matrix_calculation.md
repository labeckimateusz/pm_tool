# Distance Matrix Calculation Algorithm

**Owner:** Tech Lead
**Status:** Active
**Last Updated:** 2025-11-14

This document describes the architecture and algorithm used for calculating the distance matrix in the warehouse.

---

## 1. Core Architecture

The system uses a **two-phase architecture** to separate the heavy computation of matrix building from the fast, real-time lookup of distances.

### 1.1. Admin Phase: Matrix Building

-   **Component:** `DistanceMatrixBuilder`
-   **Operation:** This is an admin-only task, run once during setup or when the warehouse layout changes.
-   **Process:** It creates the full distance matrix and saves it to disk.
-   **Performance:** The process is computationally intensive and should not be run in a production runtime environment. It uses caching and chunking to manage memory usage.

### 1.2. Runtime Phase: Matrix Loading & Usage

-   **Component:** `DistanceMatrix`
-   **Operation:** Runtime applications load the pre-computed matrix from disk.
-   **Process:** The `DistanceMatrix` class provides methods to load the matrix and perform fast distance lookups between locations.
-   **Performance:** Loading is very fast (<1 second), and lookups are near-instantaneous.

---

## 2. Distance Calculation Algorithm (`WarehouseMetric`)

The project uses a custom, sophisticated metric named `WarehouseMetric` that models the realistic movement of a picker in the warehouse. It is based on a hierarchy of three rules.

### Rule 1: Same Aisle, Same Physical Place

If two locations are on opposite sides of the same physical aisle structure (e.g., `WW1-03-A-015` and `WW1-04-A-015`), they share the same horizontal position.

-   **Distance:** 0 cm.
-   **Rationale:** The model simplifies that the picker does not need to move horizontally to access these locations. They are considered to be at the same point in the aisle.

### Rule 2: Same Aisle, Different Places

If two locations are in the same physical aisle but at different places, the distance is the direct walking distance between them along the aisle.

-   **Distance:** `abs(center_cm_1 - center_cm_2)`
-   **Key Feature: Coordinate Reversal:** The warehouse's `Point_0` (the starting/ending point for routes) is at the rear of the warehouse (high place numbers, e.g., 082/085). However, the raw coordinate data measures from the front. The algorithm reverses the coordinates so that all distances are calculated relative to the `Point_0` end of the aisle.
    -   **Formula:** `reversed_coord = min_coord + (max_coord - original_coord)`

### Rule 3: Different Aisles

If two locations are in different aisles, the picker must exit one aisle, travel along a main corridor, and enter the other aisle. The algorithm calculates the distance for two possible paths and takes the minimum.

-   **Path A: Front Path:** Exit/enter via the front of the aisles (at the `place 002` end).
-   **Path B: Rear Path:** Exit/enter via the rear of the aisles (at the `place 082` end for most rows, `place 085` for row 3, near `Point_0`).
-   **Distance:** `min(distance_front_path, distance_rear_path)`

The distance along the main corridor between the aisles is retrieved from `warehouse_setup.yaml`.

---

## 3. Point_0 (Start/End of Route) Calculations

`Point_0` is the depot or packing station, located at the rear of the warehouse. Distances to and from `Point_0` are calculated on-demand and are not part of the pre-computed matrix.

### 3.1. Start of Route: `Point_0` to First Location

-   **Path:** The picker travels from `Point_0` down the main corridor to the entrance of the target aisle (at the rear) and then walks along the aisle to the location.
-   **Calculation:** `(distance_to_aisle) + (distance_from_aisle_entrance_to_location)`

### 3.2. End of Route: Last Location to `Point_0`

-   **Path:** The picker walks from the last location to the rear exit of the aisle and then travels along the main corridor back to `Point_0`.
-   **Calculation:** `(distance_from_location_to_aisle_exit) + (distance_from_aisle_to_point_0)`

---

## 4. Performance Optimizations

The implementation includes several key optimizations:

-   **Pre-computation Cache:** Location data (parsed coordinates, row min/max values) is cached during the matrix build process to speed up calculations significantly.
-   **Chunked Building:** The matrix can be built in chunks using memory-mapped files, allowing it to be generated on low-RAM systems without running out of memory. This process is also resumable.
-   **Efficient Persistence:** The final matrix and its metadata are saved in efficient binary formats (`.npy` and `.json`), allowing for very fast loading at runtime.

---

## 5. Design Patterns

The system architecture uses several established design patterns:

-   **Builder Pattern:** Separates the complex construction of the distance matrix (`DistanceMatrixBuilder`) from its representation and use (`DistanceMatrix`).
-   **Strategy Pattern:** Allows the distance calculation logic (the "metric") to be interchangeable. `WarehouseMetric` is one such strategy.
-   **Factory Pattern:** Used to select and create the appropriate distance metric based on configuration.
