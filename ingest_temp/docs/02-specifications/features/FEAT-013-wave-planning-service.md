# FEAT-013: Wave Planning Service

## 1. Overview
**Feature ID**: FEAT-013
**Type**: Core Logic / Service Layer
**Status**: ✅ STABLE

The Wave Planning Service is the central brain of the application, responsible for grouping shipments into waves using specific algorithms (V1, V2, V2c) while respecting constraints (B2B/B2C separation, volume limits, weight limits).

## 2. Algorithms

### 2.1. V1 (Legacy/Baseline)
- **Logic**: "Last Aisle" monotonic sort.
- **Behavior**: Sorts all items by location, cuts waves when constraints are met.
- **Pros**: Simple, strictly follows warehouse flow.
- **Cons**: Can split orders inefficiently.

### 2.2. V2 (Overlap)
- **Logic**: Cardinal Range Overlap.
- **Behavior**: Groups orders that share similar aisles/sections.

### 2.3. V2c (Distance-Aware)
- **Logic**: Distance optimization.
- **Behavior**: Uses the Distance Matrix to find the "nearest neighbor" shipments to add to the current wave.

## 3. Constraints
- **B2C Waves**: Max 20 shipments, 500kg, 5m³.
- **B2B Waves**: Max 6 shipments, 1000kg, 10m³.
- **Mixed**: Configurable via `WaveFactory`.

## 4. Implementation details
- **Class**: `WavePlanningService`
- **Location**: `src/liewood_wave_optimizer/wave_planning/wave_planning_service.py`
- **Input**: `pd.DataFrame` of shipments.
- **Output**: List of `Wave` objects.

## 5. Validation
- **Tests**: `tests/test_wave_planning_service_algorithms.py`
- **Status**: All tests passing.
