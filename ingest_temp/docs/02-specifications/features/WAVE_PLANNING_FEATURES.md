# Wave Planning & Optimization - Features

## Overview

System planowania fal pikingowych z wieloma algorytmami optymalizacji i zaawansowaną wizualizacją tras.

---

## 🎯 Core Features

### 1. Multiple Wave Planning Algorithms

System oferuje 3 algorytmy planowania fal:

#### **V1: Last Aisle (M. Dombek Baseline)**
- **Opis**: Oryginalny algorytm Michała Dombka
- **Strategia**: Sortowanie zamówień według ostatniej alejki (max AISLE_NR)
- **Złożoność**: O(n log n)
- **Zalety**:
  - Bardzo szybki
  - Prosty w implementacji
  - Nie wymaga szczegółowej mapy magazynu
- **Wady**:
  - Ignoruje początek trasy
  - Nie optymalizuje rzeczywistego dystansu
  - Może tworzyć fale o niskiej gęstości

#### **V2: Cardinal Range Overlap (Improved)**
- **Opis**: Ulepszona wersja wykorzystująca pełny zakres kardynalny
- **Strategia**: Sortowanie po MIN_CARDINAL, minimalizacja span fali, maksymalizacja overlap
- **Złożoność**: O(n log n) do O(n²) w wersji best-fit
- **Zalety**:
  - Uwzględnia pełen zakres trasy (MIN→MAX)
  - Optymalizuje overlap między zamówieniami
  - Lepsze wykorzystanie przestrzeni
- **Wady**:
  - Wolniejszy niż V1
  - Bardziej złożony

#### **V2c: Distance-Aware (Optimal)**
- **Opis**: Optymalizacja wykorzystująca distance matrix
- **Strategia**: Minimalizacja rzeczywistego dystansu z pre-built distance matrix
- **Status**: Placeholder (przygotowane do implementacji)
- **Zalety**:
  - Najdokładniejszy - używa rzeczywistych dystansów
  - Uwzględnia układ magazynu
- **Wady**:
  - Bardzo wolny O(n² × m)
  - Wymaga pre-built distance matrix

### 2. Algorithm Benchmarking

**Moduł**: `WaveBenchmark`

Porównuje wydajność algorytmów:
- Liczba stworzonych fal
- Średnie wykorzystanie objętości/wagi
- Całkowity dystans (jeśli dostępny)
- Czas wykonania

**Metryki**:
- Total Waves
- Avg Volume Utilization %
- Avg Weight Utilization %
- Avg Shipments/Wave
- Total Distance (m)
- Avg Distance/Wave (m)
- Execution Time (ms)

**UI**: Wave Planning → Benchmarks & Visualization → Run Benchmark Comparison

### 3. Route Visualization

**Moduł**: `WaveRouteVisualizer`

Wizualizuje trasy pickerów na layoucie magazynu:
- **Mapa magazynu**: 2D layout z rzędami, alejkami, lokalizacjami
- **Trasa pickera**: Linia łącząca kolejne lokalizacje
- **Gradient kolorów**: Zielony (start) → Żółty (środek) → Czerwony (koniec)
- **Numery sekwencji**: 1, 2, 3... pokazujące kolejność zbierania
- **Cardinal numbers**: W hover info
- **Start/End markers**: Gwiazdy (zielona/czerwona)

**UI**: Wave Planning → Benchmarks & Visualization → Visualize Picker Routes

### 4. Distance Calculation

**Moduł**: `WaveDistanceCalculator`

Oblicza dystanse dla fal:
- **Distance Matrix Mode**: Używa pre-built matrix (dokładne)
- **Fallback Mode**: Estymacja na podstawie cardinal span
- **Metryki**:
  - `total_distance_m`: Całkowity dystans (Point_0 → locations → Point_0)
  - `picking_distance_m`: Dystans między lokalizacjami
  - `start_distance_m`: Dystans od Point_0 do pierwszej lokalizacji
  - `end_distance_m`: Dystans od ostatniej lokalizacji do Point_0
  - `avg_distance_per_item_m`: Średni dystans na item

### 5. Monotonic Routing Validation

System waliduje czy trasa jest monotoniczna (bez backtrackingu):
- **Strictly Increasing Cardinal Numbers**: CARDINAL_NR[i] < CARDINAL_NR[i+1]
- **No Backtracking**: Piker nigdy nie cofa się
- **Validation Results**: Pokazywane w UI jako ✅ Valid lub ❌ Invalid

---

## 🛠️ Configuration

### Algorithm Selection

W `optimization_config.json`:

```json
{
  "wave_algorithm": {
    "type": "range_overlap",
    "options": {
      "use_best_fit": false,
      "overlap_weight": 0.5,
      "distance_matrix_path": "data/processed/distance_matrix.npy"
    }
  }
}
```

**Parameters**:
- `type`: `"last_aisle"`, `"range_overlap"`, `"distance_aware"`
- `use_best_fit`: `true` = V2b (best fit selection), `false` = V2 (sequential)
- `overlap_weight`: Waga overlapping w funkcji kosztu (0.0-1.0)
- `distance_matrix_path`: Ścieżka do pre-built distance matrix

### Wave Constraints

```json
{
  "wave_constraints": {
    "B2C": {
      "max_volume_m3": 5.0,
      "max_weight_kg": 500.0,
      "max_shipments": 20,
      "wave_type": "B2C"
    },
    "B2B": {
      "max_volume_m3": 10.0,
      "max_weight_kg": 1000.0,
      "max_shipments": 6,
      "wave_type": "B2B"
    }
  }
}
```

---

## 🖥️ NiceGUI Wave Planning (User)

The NiceGUI Wave Planning user page exposes:
- **Wave Constraints Configuration** (B2C/B2B max volume, weight, shipments)
- **Wave Planning Options** (separate single/multi, ship date, keep orders together)
- **Save Configuration** button that writes to `config/optimization_config.json`

These settings are applied when creating waves on the user page.

---

## 📊 Usage Examples

### Creating Waves with Algorithm Selection

```python
from liewood_wave_optimizer.wave_planning import WavePlanningService

# V1: M. Dombek Last Aisle
planner = WavePlanningService(algorithm_type='last_aisle')
waves = planner.plan_all_waves(enriched_items, shipment_summary)

# V2: Range Overlap
planner = WavePlanningService(algorithm_type='range_overlap')
waves = planner.plan_all_waves(enriched_items, shipment_summary)

# V2b: Range Overlap with Best Fit
planner = WavePlanningService(
    algorithm_type='range_overlap',
    algorithm_options={'use_best_fit': True}
)
waves = planner.plan_all_waves(enriched_items, shipment_summary)
```

### Running Benchmarks

```python
from liewood_wave_optimizer.wave_planning import WaveBenchmark

# Define algorithms to compare
algorithms = [
    ('last_aisle', {}),
    ('range_overlap', {}),
    ('range_overlap', {'use_best_fit': True})
]

# Run benchmark
benchmark = WaveBenchmark()
results = benchmark.compare_algorithms(
    algorithms=algorithms,
    enriched_items=enriched_items,
    shipment_summary=shipment_summary,
    wave_constraints=wave_constraints
)

# Create comparison table
comparison_df = benchmark.create_comparison_table(results)
print(comparison_df)
```

### Visualizing Routes

```python
from liewood_wave_optimizer.wave_planning import WaveRouteVisualizer
import yaml

# Load warehouse config
with open('warehouse_setup.yaml') as f:
    wh_config = yaml.safe_load(f)

# Create visualizer
visualizer = WaveRouteVisualizer(
    layout_csv_path='layout_main_reference.csv',
    warehouse_config=wh_config
)

# Visualize wave route
fig = visualizer.visualize_wave_route(
    wave=wave_dict,
    show_sequence_numbers=True,
    show_cardinal_numbers=True
)
fig.show()
```

### Calculating Distances

```python
from liewood_wave_optimizer.wave_planning import WaveDistanceCalculator

# Create calculator
distance_calc = WaveDistanceCalculator()

# Calculate for all waves
waves_with_distances = distance_calc.calculate_all_waves_distance(waves_all)

# Access distance metrics
for wave in waves_with_distances['B2C_SINGLE']:
    print(f"Wave #{wave['wave_id']}: {wave['total_distance_m']:.1f}m")
```

---

## 🎮 UI Workflow

### Standard Wave Creation

1. **Load Data** (Wave Planning → Load Data)
   - Upload shipments, stock, structures

2. **Select Algorithm** (Wave Planning → Create Waves)
   - Choose: V1 (Last Aisle), V2 (Range Overlap), V2c (Distance-Aware)
   - For V2: Toggle "Use Best Fit (V2b)"

3. **Run Wave Planning**
   - Click "Run Wave Planning"
   - System creates waves, applies monotonic routing, calculates distances

4. **View Results** (Wave Planning → Results & Analytics)
   - Browse waves by order class
   - View metrics (volume, weight, distance)
   - Check routing validity

### Benchmarking Algorithms

1. **Load Data** (Wave Planning → Load Data)

2. **Run Benchmark** (Wave Planning → Benchmarks & Visualization)
   - Click "Run Benchmark Comparison"
   - Compares V1, V2, V2b simultaneously
   - Shows comparison table and detailed metrics

3. **Analyze Results**
   - Compare total waves
   - Compare utilization rates
   - Compare execution times
   - Compare distances (if available)

### Visualizing Routes

1. **Create Waves or Run Benchmark**

2. **Select Wave** (Wave Planning → Benchmarks & Visualization)
   - Choose algorithm (if from benchmark)
   - Choose order class
   - Choose specific wave

3. **Configure Visualization**
   - Toggle "Show Sequence Numbers"
   - Toggle "Show Cardinal Numbers (hover)"

4. **View Route**
   - Click "Visualize Route"
   - Interactive plotly chart
   - Hover over markers for details
   - View route statistics below

---

## 📈 Performance Comparison

Based on analysis of 26 test shipments:

| Metric | V1 (Last Aisle) | V2 (Range Overlap) |
|--------|----------------|-------------------|
| Total Waves | 4 | 4 |
| Avg Volume Util | ~2% | ~2% |
| Avg Weight Util | ~1.8% | ~1.8% |
| Avg Shipments/Wave | 4.5 | 4.5 |
| Execution Time | ~30ms | ~35ms |

**Note**: Differences more pronounced on larger datasets with higher overlap potential.

---

## 🔍 Key Insights from Data Analysis

- **73% of shipments have overlapping cardinal ranges** → V2 has high potential
- **Median cardinal span: 5,828** → Very sparse distribution
- **Correlation SPAN ↔ NUM_ITEMS: 0.88** → Larger orders = longer routes
- **15/26 pairs show containment** → One order fully within another's range

**Recommendation**: Use V2 (Range Overlap) as default for production.

---

## 🚀 Future Enhancements

1. **V2c Distance-Aware Implementation**
   - Full integration with distance matrix
   - Real distance optimization

2. **Machine Learning Optimization**
   - Learn optimal wave compositions from historical data
   - Predict picking times

3. **Multi-Picker Coordination**
   - Assign multiple pickers to large waves
   - Avoid collisions

4. **Real-Time Wave Adjustment**
   - Dynamic re-planning based on stock changes
   - Priority handling for urgent orders

---

## 📚 Related Documentation

- [Wave Algorithms Specification](../specifications/algorithms/WAVE_ALGORITHMS_SPECIFICATION.md)
- [Distance Matrix Algorithm](../specifications/algorithms/DISTANCE_MATRIX_ALGORITHM_SPEC.md)
- [Optimization Approaches](../analysis_and_reports/optimization_approaches.md)
