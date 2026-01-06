# TimeConstrainedMonotonicRouter

**Last Updated:** 2025-11-10

## 1. Przegląd

`TimeConstrainedMonotonicRouter` to zaawansowany komponent optymalizacyjny, który rozszerza podstawowy `MonotonicRouter`. Jego głównym zadaniem jest generowanie tras w magazynie z uwzględnieniem okien czasowych (`time windows`) przypisanych do poszczególnych lokalizacji.

Algorytm ten jest kluczowy w scenariuszach, gdzie dostęp do pewnych części magazynu jest ograniczony czasowo (np. z powodu trwających prac, dostaw lub specyficznych wymagań operacyjnych).

## 2. Przypadki użycia

- **Planowanie tras z ominięciem stref czasowo niedostępnych**: Jeśli dana alejka jest zamknięta do godziny 10:00, router nie zaplanuje tam wizyty przed tym czasem.
- **Priorytetyzacja zadań z krótkim terminem**: Lokalizacje z wcześniejszym "deadlinem" są odwiedzane w pierwszej kolejności.
- **Obsługa "gorących" zamówień**: Umożliwia włączenie do fali zleceń, które muszą być zrealizowane w ścisłych ramach czasowych.

## 3. API Reference

### `TimeConstrainedMonotonicRouter(travel_speed_mps: float, step_distance_m: float)`

- **`travel_speed_mps`**: Prędkość poruszania się pickera w metrach na sekundę.
- **`step_distance_m`**: Dystans jednego kroku w metrach (używane do obliczenia czasu podróży).

### `optimize_route_with_time_windows(locations: pd.DataFrame, start_time_str: str) -> pd.DataFrame`

Główna metoda optymalizacyjna.

- **`locations`**: DataFrame z lokalizacjami do odwiedzenia. Musi zawierać kolumny `SP_NR`, `cardinal_nr`, `time_window_start`, `time_window_end`.
- **`start_time_str`**: Czas rozpoczęcia trasy w formacie "HH:MM".
- **Zwraca**: Posortowany DataFrame z optymalną trasą.
- **Rzuca**: `NoFeasibleRouteFoundError`, jeśli nie można znaleźć trasy spełniającej wszystkie ograniczenia.

## 4. Przykłady użycia

```python
import pandas as pd
from liewood_wave_optimizer.optimization.time_constrained_router import TimeConstrainedMonotonicRouter, NoFeasibleRouteFoundError

# Inicjalizacja routera
router = TimeConstrainedMonotonicRouter(travel_speed_mps=1.0, step_distance_m=10.0)

# Przykładowe dane
data = {
    'SP_NR': ['LOC-A', 'LOC-B', 'LOC-C', 'LOC-D', 'LOC-E'],
    'cardinal_nr': [1, 2, 3, 4, 5],
    'time_window_start': ['08:00', '08:10', None, '08:00', '09:00'],
    'time_window_end': ['09:00', '08:30', None, '08:20', '09:30']
}
locations_df = pd.DataFrame(data)

start_time = "08:00"

try:
    # Optymalizacja trasy
    optimized_route = router.optimize_route_with_time_windows(locations_df, start_time)
    
    print("Optimized Route:")
    print(optimized_route['SP_NR'].tolist())
    # Oczekiwany output: ['LOC-D', 'LOC-B', 'LOC-A', 'LOC-E', 'LOC-C']

except NoFeasibleRouteFoundError as e:
    print(f"Error: {e}")
```

## 5. Time Windows

Okna czasowe definiują, kiedy dana lokalizacja jest dostępna.

- **`time_window_start`**: Godzina, od której można odwiedzić lokalizację. Jeśli picker dotrze wcześniej, musi poczekać.
- **`time_window_end`**: Ostateczny termin (deadline) na odwiedzenie lokalizacji.

Algorytm sortuje lokalizacje rosnąco według `time_window_end`. Lokalizacje bez zdefiniowanego końca okna (`None`) otrzymują domyślny, odległy termin w przyszłości (`pd.Timestamp('2099-12-31')`), co daje im najniższy priorytet.

## 6. Ograniczenia i założenia

- **Stabilność sortowania**: W przypadku identycznych terminów `time_window_end`, dodatkowym kryterium sortowania jest `cardinal_nr`, aby zapewnić deterministyczną kolejność.
- **Brak deadline'u**: Lokalizacje z `time_window_end` ustawionym na `None` są traktowane jako najmniej pilne. Użycie `pd.Timestamp('2099-12-31')` zamiast `datetime.max` zapobiega błędom przepełnienia w bibliotece Pandas.
- **Brak trasy**: Jeśli po optymalizacji trasa nadal narusza okna czasowe (np. jest fizycznie niemożliwa do zrealizowania), rzucany jest wyjątek `NoFeasibleRouteFoundError`.

## 7. Testy

Pełny zestaw testów dla tego komponentu znajduje się w pliku:
- [`tests/test_time_constrained_router.py`](../../tests/test_time_constrained_router.py)

Testy weryfikują m.in.:
- Poprawność sortowania z uwzględnieniem okien czasowych.
- Obsługę sytuacji wymagających czekania.
- Poprawne rzucanie wyjątków dla niemożliwych tras.
- Odporność na brakujące dane w oknach czasowych.
