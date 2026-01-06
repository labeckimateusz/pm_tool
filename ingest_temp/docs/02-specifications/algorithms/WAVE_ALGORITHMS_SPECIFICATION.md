# Specyfikacja Algorytmów Planowania Fal

## Ograniczenia i Wymagania

### Ograniczenie Fundamentalne: Monotoniczny Routing
Piker **MUSI** poruszać się po magazynie w kolejności **rosnących numerów porządkowych** (CARDINAL_NR).
- Nie ma optymalizacji trasy w ramach fali (nie TSP)
- Trasa jest **z góry narzucona** przez numery porządkowe
- Żadnego backtrackingu (cofania się)

### Problem Optymalizacyjny
Optymalny **podział zamówień na fale** (Set Partitioning), aby:
- Minimalizować sumę dystansów wszystkich fal
- Respektować ograniczenia objętości/wagi/liczby zamówień
- Respektować daty wysyłki (priorytet biznesowy)

---

## Algorytm V1: M. Dombek "Last Aisle" (BAZOWY)

### Implementacja Poprawna
```python
1. Dla każdego zamówienia oblicz LAST_AISLE = max(AISLE_NR)
2. Sortuj zamówienia rosnąco według (LAST_AISLE, SHIPMENT_ID)
3. Grupuj chciwie sekwencyjnie:
   - Dodaj kolejne zamówienie do bieżącej fali
   - Jeśli przekroczone limity (volume/weight/count), zamknij falę i zacznij nową
```

### Zalety
✅ Bardzo prosty i szybki
✅ Nie wymaga szczegółowej mapy magazynu
✅ Łatwy w debugowaniu

### Wady (z analizy danych)
❌ **Ignoruje początek trasy** - dwa zamówienia z last_aisle=11 mają:
   - Shipment A: Cardinal 1219→26657 (span 25438)
   - Shipment B: Cardinal 2118→28260 (span 26142)
   - Ich łączenie powoduje ogromny span!

❌ **Ignoruje produkty w alejkach pośrednich** - nie zna pełnej ścieżki

❌ **Nie optymalizuje rzeczywistego dystansu** - alejka ≠ dystans

❌ **Może tworzyć fale o niskiej gęstości** - łączy zamówienia rzadkie z gęstymi

---

## Algorytm V2: "Cardinal Range Overlap" (ZAAWANSOWANY)

### Koncepcja
Zamiast sortować po ostatniej alejce, **optymalizuj zakres kardynalny** całej fali.

Dla każdego zamówienia znamy:
- `MIN_CARDINAL` = pierwsza lokalizacja
- `MAX_CARDINAL` = ostatnia lokalizacja
- `SPAN` = MAX - MIN
- `DENSITY` = NUM_ITEMS / (SPAN + 1)

### Kluczowe Metryki Fali
```python
wave_min = min(shipment.MIN_CARDINAL for all shipments in wave)
wave_max = max(shipment.MAX_CARDINAL for all shipments in wave)
wave_span = wave_max - wave_min
wave_density = total_items / (wave_span + 1)
```

### Strategia Grupowania: "Best Fit by Overlap"

#### Krok 1: Sortowanie wstępne
```python
# Sortuj zamówienia według MIN_CARDINAL (początek trasy)
shipments = sorted(shipments, key=lambda s: (s.MIN_CARDINAL, s.MAX_CARDINAL))
```

#### Krok 2: Greedy with Smart Cost Function
```python
def calculate_addition_cost(shipment, current_wave):
    """Oblicz koszt dodania shipment do fali."""

    if wave is empty:
        return 0  # Pierwsza wysyłka - brak kosztu

    # Current wave range
    current_min = current_wave.min_cardinal
    current_max = current_wave.max_cardinal
    current_span = current_max - current_min

    # New wave range if we add this shipment
    new_min = min(current_min, shipment.MIN_CARDINAL)
    new_max = max(current_max, shipment.MAX_CARDINAL)
    new_span = new_max - new_min

    # Cost = increase in span
    span_increase = new_span - current_span

    # Bonus: Overlap (im więcej overlap, tym mniejszy koszt)
    overlap_start = max(current_min, shipment.MIN_CARDINAL)
    overlap_end = min(current_max, shipment.MAX_CARDINAL)
    overlap = max(0, overlap_end - overlap_start)

    # Final cost (lower is better)
    cost = span_increase - (overlap * 0.5)

    return cost
```

#### Krok 3: Budowanie Fal
```python
waves = []
current_wave = empty

for shipment in sorted_shipments:
    # Check constraints
    if wave_would_exceed_limits(current_wave, shipment):
        # Close current wave
        waves.append(current_wave)
        current_wave = new_wave()

    # Add shipment to wave
    current_wave.add(shipment)
    current_wave.update_metrics()

# Add final wave
if current_wave.has_shipments():
    waves.append(current_wave)
```

### Wariant V2b: "Best Available Fit"
Zamiast dodawać sekwencyjnie, **wybieraj najlepsze dopasowanie** z pozostałych zamówień:

```python
current_wave = empty
remaining_shipments = all_shipments.copy()

while remaining_shipments:
    if current_wave is empty:
        # Start with earliest MIN_CARDINAL
        best = remaining_shipments[0]
    else:
        # Find shipment with LOWEST addition cost
        best = min(remaining_shipments,
                   key=lambda s: calculate_addition_cost(s, current_wave))

    # Check if fits
    if wave_would_exceed_limits(current_wave, best):
        # Close wave, start new
        waves.append(current_wave)
        current_wave = new_wave()
        continue

    # Add best fit
    current_wave.add(best)
    remaining_shipments.remove(best)
```

### Zalety V2
✅ **Uwzględnia pełen zakres trasy** (MIN→MAX)
✅ **Optymalizuje overlap** - łączy zamówienia o podobnych zakresach
✅ **Minimalizuje span fali** - krótsze trasy
✅ **Świadom gęstości** - preferuje zwarte grupy
✅ **Może używać distance matrix** - rzeczywisty dystans zamiast span

### Wady V2
❌ Wolniejszy niż V1 (O(n²) w wariancie V2b vs O(n log n) w V1)
❌ Bardziej skomplikowany w implementacji
❌ Wymaga obliczeń MIN/MAX per zamówienie

---

## Algorytm V2c: "Distance-Aware Grouping" (OPCJONALNY)

### Koncepcja
Jeśli mamy **pre-built distance matrix**, możemy używać **rzeczywistego dystansu** zamiast span.

```python
def calculate_wave_distance(wave, distance_matrix):
    """Oblicz rzeczywisty dystans fali używając distance matrix."""

    # Get all locations in wave, sorted by CARDINAL_NR
    locations = sorted(wave.all_sp_nr(), key=lambda sp: cardinal_nr[sp])

    # Calculate distance: Point_0 → loc1 → loc2 → ... → locN → Point_0
    total_distance = 0
    current = "Point_0"

    for loc in locations:
        total_distance += distance_matrix.get_distance(current, loc)
        current = loc

    # Return to start
    total_distance += distance_matrix.get_distance(current, "Point_0")

    return total_distance

def calculate_addition_cost_with_distance(shipment, wave, distance_matrix):
    """Koszt = wzrost rzeczywistego dystansu."""

    current_distance = calculate_wave_distance(wave, distance_matrix)

    # Simulate adding shipment
    wave_copy = wave.copy()
    wave_copy.add(shipment)
    new_distance = calculate_wave_distance(wave_copy, distance_matrix)

    cost = new_distance - current_distance
    return cost
```

### Zalety V2c
✅ **Najdokładniejszy** - używa rzeczywistych dystansów
✅ **Uwzględnia układ magazynu** - blokady, przejścia, itp.

### Wady V2c
❌ **Bardzo wolny** - O(n² × m) gdzie m = liczba lokalizacji per fala
❌ **Wymaga distance matrix** - musi być pre-built
❌ **Overhead pamięciowy** - dystanse dla wszystkich par lokalizacji

---

## Porównanie Algorytmów

| Cecha | V1 (Last Aisle) | V2 (Range Overlap) | V2c (Distance) |
|-------|----------------|-------------------|----------------|
| Złożoność czasowa | O(n log n) | O(n²) | O(n² × m) |
| Wymagania | Tylko AISLE_NR | MIN/MAX CARDINAL | Distance Matrix |
| Dokładność | Niska | Średnia | Wysoka |
| Szybkość | Bardzo szybki | Średni | Wolny |
| Jakość fal | Suboptymalny | Dobry | Optymalny |

---

## Implementacja w Kodzie

### Struktura Klas
```python
class WaveAlgorithm(ABC):
    """Base class for wave planning algorithms."""

    @abstractmethod
    def sort_shipments(self, shipments, items):
        """Return sorted list of shipments."""
        pass

    @abstractmethod
    def calculate_addition_cost(self, shipment, wave):
        """Return cost of adding shipment to wave."""
        pass

class LastAisleAlgorithm(WaveAlgorithm):
    """M. Dombek V1: Sort by last aisle."""
    pass

class RangeOverlapAlgorithm(WaveAlgorithm):
    """V2: Optimize cardinal range overlap."""
    pass

class DistanceAwareAlgorithm(WaveAlgorithm):
    """V2c: Optimize using distance matrix."""
    pass
```

### Konfiguracja
```json
{
  "wave_planning_algorithm": "range_overlap",  // Options: "last_aisle", "range_overlap", "distance_aware"
  "algorithm_options": {
    "use_best_fit": true,        // V2b: wybieraj najlepsze dopasowanie
    "overlap_weight": 0.5,       // Waga overlap w funkcji kosztu
    "distance_matrix_path": "data/processed/distance_matrix.npy"
  }
}
```

---

## Wnioski z Analizy Danych

Na podstawie 26 zamówień testowych:

1. **73% zamówień ma nakładające się zakresy** → V2 powinien być znacznie lepszy
2. **Korelacja SPAN ↔ NUM_ITEMS = 0.88** → większe zamówienia = dłuższe trasy
3. **Mediana gęstości = 0.001** → bardzo rzadkie rozmieszczenie, dużo "luk"
4. **15/26 par to containment** → jedno zamówienie zawiera drugie w swoim zakresie

**Rekomendacja:**
- **Produkcja**: Użyj V2 (Range Overlap) jako domyślny
- **Testing**: Porównaj V1 vs V2 vs V2c na rzeczywistych danych
- **Fallback**: V1 (Last Aisle) jako backup dla bardzo dużych datasetsów
