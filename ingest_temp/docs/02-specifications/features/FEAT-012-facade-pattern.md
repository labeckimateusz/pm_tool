# FEAT-012: Picker Optimization Facade

## 1. Overview
**Feature ID**: FEAT-012
**Type**: Architectural Pattern (Structural)
**Status**: ✅ STABLE

The Picker Optimization Facade provides a simplified, unified interface to the complex subsystems of the Wave Optimizer. It orchestrates the interaction between Data Converters, Distance Matrix calculation, Wave Creation, and Policy application.

## 2. Problem Statement
The system grew to include multiple complex subsystems:
- `LocationConverter` for coordinate mapping
- `DistanceMatrixBuilder` for pathfinding
- `WaveFactory` for creating wave objects
- `WaveOptimizer` for applying logic

Clients (UI, scripts) had to manually instantiate and wire these dependencies, leading to:
- High coupling
- Leaky abstractions
- Complex initialization code
- "God scripts" that did too much setup

## 3. Solution: Facade Pattern
We implemented a `PickerOptimizationFacade` class that hides this complexity behind a simple API.

### 3.1. Key Capabilities
- **One-Step Optimization**: `optimize_from_file()`
- **Lazy Initialization**: Subsystems are created only when needed.
- **State Management**: Tracks loaded data, matrix status, and generated waves.
- **Format Agnostic**: Handles CSV/Excel transparently.

## 4. Interface Design

```python
class PickerOptimizationFacade:
    def load_data(self, source: str) -> None: ...
    def build_distance_matrix(self) -> None: ...
    def create_waves(self, algorithm: str = "v2c") -> List[Wave]: ...
    def save_results(self, output_dir: str) -> Dict[str, str]: ...
```

## 5. Dependencies
- `src.liewood_wave_optimizer.facade`
- `src.liewood_wave_optimizer.data.converters`
- `src.liewood_wave_optimizer.optimization.distance_matrix`
- `src.liewood_wave_optimizer.wave_factory`

## 6. Validation
- **Tests**: `tests/test_facade.py`
- **Coverage**: > 80%
