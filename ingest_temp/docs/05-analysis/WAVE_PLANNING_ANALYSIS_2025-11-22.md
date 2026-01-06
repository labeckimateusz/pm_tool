# Analiza Wave Planning - Raport Problemów
**Data:** 2025-11-22
**Moduł:** Wave Planning & Routing
**Status:** 🔴 KRYTYCZNE PROBLEMY ZNALEZIONE

---

## 🎯 Executive Summary

Znaleziono **5 głównych problemów** w module Wave Planning:

1. ❌ **Duplikacja konfiguracji algorytmu** (2 miejsca wyboru)
2. 🔴 **KRYTYCZNY: Błędna implementacja algorytmu M. Dombka**
3. ⚠️ **Current Configuration nie aktualizuje się w UI**
4. 🟡 **Brak priorytetyzacji lokalizacji posadzkowych (floor)**
5. 🔴 **Backtracking errors - nieporawne sortowanie tras**

---

## Problem #1: Duplikacja Wyboru Algorytmu

### Obserwacja
W UI znajdują się DWA miejsca do wyboru algorytmu wave planning:
- **Zakładka "Configuration"** → Wave Planning Algorithm
- **Zakładka "Create Waves"** → Algorithm selection dropdown

### Analiza Kodu
```python
# admin_ui.py:3072
planner = WavePlanningService(
    algorithm_type=selected_algo,  # ← Używa selected_algo z UI
    algorithm_options=algo_options
)
```

Kod **ignoruje** konfigurację z zakładki Configuration i używa `selected_algo` wybranego w "Create Waves".

### Impact
- **Konfuzja użytkownika**: Nie wiadomo który wybór jest aktywny
- **Niespójność**: Config file vs UI selection
- **Duplikacja logiki**: Ten sam wybór w dwóch miejscach

### Rozwiązanie
**Opcja A (Recommended):**
- Usuń wybór algorytmu z "Create Waves"
- Używaj TYLKO konfiguracji z zakładki "Configuration"
- Pokaż aktualny algorytm jako read-only info w "Create Waves"

**Opcja B:**
- Usuń z Configuration
- Wybieraj algorytm TYLKO w "Create Waves" (per-run selection)

---

## Problem #2: 🔴 KRYTYCZNY - Błędna Implementacja Algorytmu M. Dombka

### Specyfikacja vs Implementacja

#### JAK POWINNO BYĆ (według `WAVE_ALGORITHMS_SPECIFICATION.md`):

```python
# Algorytm V1: M. Dombek "Last Aisle" - BASELINE
# Linie 19-28 w specyfikacji

def dombek_v1_correct():
    """Poprawna implementacja metody M. Dombka"""

    # Krok 1: Dla każdego zamówienia oblicz LAST_AISLE
    for shipment in shipments:
        shipment.last_aisle = max(item.AISLE_NR for item in shipment.items)

    # Krok 2: Sortuj zamówienia rosnąco według (LAST_AISLE, SHIPMENT_ID)
    sorted_shipments = sorted(shipments,
                            key=lambda s: (s.last_aisle, s.shipment_id))

    # Krok 3: Grupuj chciwie sekwencyjnie
    waves = []
    current_wave = []

    for shipment in sorted_shipments:
        if wave_would_exceed_limits(current_wave, shipment):
            waves.append(current_wave)
            current_wave = []
        current_wave.add(shipment)

    return waves
```

#### JAK JEST ZAIMPLEMENTOWANE:

**Część 1: Sortowanie zamówień (wave_algorithms.py:158-159)** ✅ OK
```python
class LastAisleAlgorithm:
    def sort_shipments(self, shipment_summary, enriched_items):
        # ... oblicz max_aisle per shipment ...

        # Sortuj po MAX_AISLE (last aisle), potem SHIPMENT_ID
        results.sort(key=lambda x: (x[1].max_aisle, x[0]))  # ✅ POPRAWNE!

        return results
```

**Część 2: Sortowanie itemów W FALI (wave_planning_service.py:163-178)** ❌ BŁĄD
```python
def sort_for_monotonic_routing(items_df, keep_orders_together=True):
    if keep_orders_together:
        # Version 2: M. Dombek IMPROVED ← ❌ TO NIE JEST DOMBEK!
        sorted_df = items_df.sort_values(
            by=['SHIPMENT_ID', 'CARDINAL_NR'],  # ← BŁĄD!
            ascending=[True, True]
        )
    else:
        # Version 1: M. Dombek EXACT ← ✅ To jest OK
        sorted_df = items_df.sort_values(
            by=['CARDINAL_NR'],  # ✅ POPRAWNE
            ascending=[True]
        )
```

### Problem: "Keep Orders Together" = Forced Backtracking

Gdy `keep_orders_together=True`:
1. Algorytm sortuje itemy po **SHIPMENT_ID NAJPIERW**, potem po CARDINAL_NR
2. To powoduje że **ZMUSZA** picker do odwiedzenia wszystkich lokalizacji zamówienia A, potem B, potem C
3. Jeśli zamówienia mają produkty w różnych strefach magazynu → **BACKTRACKING**

#### Przykład Błędu:

**Fala zawiera:**
- Zamówienie A: produkty w CARDINAL 1000, 1500, 2000
- Zamówienie B: produkty w CARDINAL 15000, 18000, 20000
- Zamówienie C: produkty in CARDINAL 5000, 6000, 7000

**Z keep_orders_together=True:**
```
Sortowanie: SHIPMENT_ID first → [A, B, C]
Trasa: 1000 → 1500 → 2000 → 15000 → 18000 → 20000 → 5000 → 6000 → 7000
                              ↑_________________________________↑
                              BACKTRACKING! (20000 → 5000)
```

**✅ Poprawnie (keep_orders_together=False):**
```
Sortowanie: CARDINAL_NR only → [1000, 1500, 2000, 5000, 6000, 7000, 15000, 18000, 20000]
Trasa: A → A → A → C → C → C → B → B → B
       ✅ Monotonic! Żadnego backtrackingu!
```

### Dlaczego To Jest Problem?

**Metoda M. Dombka NIE zakłada trzymania zamówień razem!**

Według specyfikacji (linie 5-10):
```
Ograniczenie Fundamentalne: Monotoniczny Routing
- Piker MUSI poruszać się w kolejności ROSNĄCYCH numerów porządkowych (CARDINAL_NR)
- Nie ma optymalizacji trasy w ramach fali (nie TSP)
- Trasa jest Z GÓRY NARZUCONA przez numery porządkowe
- Żadnego backtrackingu (cofania się)
```

**Konkluzja:** `keep_orders_together=True` **łamie** fundamentalną zasadę metody Dombka!

### Rozwiązanie

**Opcja 1: Usuń keep_orders_together (Recommended)**
```python
def sort_for_monotonic_routing(items_df):
    """Sort ONLY by CARDINAL_NR - pure Dombek method"""
    return items_df.sort_values('CARDINAL_NR', ascending=True)
```

**Opcja 2: Zmień nazwę wersji**
```python
if keep_orders_together:
    # UWAGA: To NIE jest metoda Dombka! To jest modyfikacja która może
    # powodować backtracking. Użyj tylko gdy wymagane biznesowo.
    sorted_df = items_df.sort_values(['SHIPMENT_ID', 'CARDINAL_NR'])
    logger.warning("Using shipment-first sorting - may cause backtracking!")
```

---

## Problem #3: Current Configuration Nie Aktualizuje Się

### Lokalizacja
`admin_ui.py:3024-3030` - sekcja "Current Configuration" w zakładce "Create Waves"

### Problem
```python
st.info(f"""
**Current Configuration:**
- Algorithm: {algo_display}  # ← Z config file
- Separate Single/Multi: {wave_config.get('separate_single_multi', True)}
...
""")

# Ale potem UI pozwala wybrać inny algorytm:
selected_algo = st.selectbox(...)  # ← Ten jest użyty!
```

**To co pokazuje "Current Configuration" ≠ To co będzie użyte**

### Impact
- Użytkownik widzi `Algorithm: V2: Cardinal Range Overlap`
- Ale wybiera `V1: Last Aisle` w dropdown
- Myśli że fale są tworzone według V2, ale faktycznie używane jest V1
- **Brak transparentności**

### Rozwiązanie
```python
# Pokazuj AKTYWNĄ konfigurację (tę która będzie użyta)
if 'selected_algo' in locals():
    active_algo = selected_algo
else:
    active_algo = algo_config.get('type', 'range_overlap')

st.info(f"""
**Active Configuration (will be used for wave creation):**
- Algorithm: {algo_names[active_algo]}
- Separate Single/Multi: {separate_single_multi checkbox value}
- Separate by Ship Date: {separate_by_ship_date checkbox value}
- Keep Orders Together: {keep_orders_together checkbox value}
""")
```

---

## Problem #4: Lokalizacje Posadzkowe (Floor) - Brak Priorytetyzacji

### Obserwacja Użytkownika
> "po utworzeniu fal nadal mam błędy z falami w których są lokalizacje typu posadzka.
> przecież znajdują się w punkcie zero więc picker powinien zaczynać w punkcie zero"

### Analiza Faktów

#### Definicja Floor Locations (`sp_class_config.yaml:83-99`):
```yaml
LIE POSADZKA:
  width_cm: 80
  places_per_module: 3
  type: "floor"
  description: "Floor-level picking locations. Can exist at any rack level."
  levels_allowed: ["A", "B", "C", "D", "E"]
```

**Fakty:**
- Lokalizacje posadzkowe **NIE znajdują się automatycznie w Point_0**
- Mają normalny CARDINAL_NR przypisany według pozycji fizycznej w magazynie
- Mogą być w dowolnym ROW_NR, AISLE_NR
- Poziom "A" = ground level (posadzka), ale to nie znaczy że są w punkcie startowym

### Prawdziwy Problem

**Lokalizacje posadzkowe są łatwiej dostępne** (nie trzeba sięgać wysoko), więc:
- Powinny być **priorytetowo wybierane** w algorytmie wave planning
- Powinny być odwiedzane **wcześniej** w trasie (jeśli są w tym samym obszarze)

**Ale algorytm tego NIE robi** - traktuje je tak samo jak wszystkie inne lokalizacje.

### Rozwiązanie

**Opcja A: Modyfikuj algorytm sortowania**
```python
def sort_for_monotonic_routing_with_floor_priority(items_df):
    """Sort items: floor locations first, then by CARDINAL_NR"""

    # Add floor priority column
    items_df['is_floor'] = items_df['SP_CLASS'] == 'LIE POSADZKA'

    # Sort: floor first (True=1, False=0), then by CARDINAL_NR
    sorted_df = items_df.sort_values(
        by=['is_floor', 'CARDINAL_NR'],
        ascending=[False, True]  # False = floor first (True > False)
    )

    return sorted_df.drop('is_floor', axis=1)
```

**Opcja B: Dodaj floor locations do wave planning cost function**
```python
def calculate_addition_cost(shipment, wave_metrics):
    # ... existing cost calculation ...

    # Bonus: Prefer shipments with floor locations
    if shipment.has_floor_locations:
        cost -= 100  # Big bonus for floor picks

    return cost
```

---

## Problem #5: Backtracking Error - Niepoprawne Sortowanie

### Screenshot Analysis

Z przesłanego screenshota:
- **Gwiazdka zielona (START)**: Na górze, wysoki CARDINAL_NR
- **Gwiazdka czerwona (END)**: Na dole (R19), niski CARDINAL_NR
- **Komunikat**: `❌ Invalid route - contains backtracking!`

### Problem

**Trasa idzie od wysokiego numeru do niskiego → TO JEST BACKTRACKING!**

Poprawna trasa (monotonic) MUSI iść: `niski → wysoki`

### Kod Walidacji

```python
# wave_planning_service.py:197-203
def validate_monotonic_route(cardinal_sequence):
    for i in range(len(cardinal_sequence) - 1):
        if cardinal_sequence[i] >= cardinal_sequence[i + 1]:
            logger.warning(f"Monotonic constraint violated:
                           {cardinal_sequence[i]} >= {cardinal_sequence[i+1]}")
            return False  # BACKTRACKING!
    return True
```

### Dlaczego To Się Dzieje?

**Możliwe przyczyny:**

1. **Sortowanie malejące zamiast rosnącego**
```python
# Sprawdź czy gdzieś jest:
items.sort_values('CARDINAL_NR', ascending=False)  # ❌ BŁĄD!
# Powinno być:
items.sort_values('CARDINAL_NR', ascending=True)   # ✅ OK
```

2. **Sortowanie po SHIPMENT_ID first** (problem #2)
```python
# Gdy keep_orders_together=True:
items.sort_values(['SHIPMENT_ID', 'CARDINAL_NR'])  # ❌ Może powodować backtracking
```

3. **Błędne dane wejściowe** - CARDINAL_NR źle przypisane w konwersji

### Jak Sprawdzić Co Jest Nie Tak?

Dodaj debug logging:
```python
def apply_monotonic_routing(waves, keep_orders_together=True):
    for wave in waves:
        items_df = pd.DataFrame(wave['items'])

        # BEFORE sorting
        logger.info(f"Wave {wave['wave_id']} BEFORE sort:")
        logger.info(f"  Cardinal range: {items_df['CARDINAL_NR'].min()} → {items_df['CARDINAL_NR'].max()}")
        logger.info(f"  First 5 cardinals: {items_df['CARDINAL_NR'].head().tolist()}")

        # Sort
        items_df = self.sort_for_monotonic_routing(items_df, keep_orders_together)

        # AFTER sorting
        logger.info(f"Wave {wave['wave_id']} AFTER sort:")
        logger.info(f"  First 5 cardinals: {items_df['CARDINAL_NR'].head().tolist()}")
        logger.info(f"  Last 5 cardinals: {items_df['CARDINAL_NR'].tail().tolist()}")

        # Validate
        cardinal_sequence = items_df['CARDINAL_NR'].tolist()
        is_valid = self.validate_monotonic_route(cardinal_sequence)

        if not is_valid:
            # Find WHERE backtracking occurs
            for i in range(len(cardinal_sequence) - 1):
                if cardinal_sequence[i] >= cardinal_sequence[i + 1]:
                    logger.error(f"BACKTRACK at position {i}: "
                               f"{cardinal_sequence[i]} → {cardinal_sequence[i+1]} "
                               f"(shipment: {items_df.iloc[i]['SHIPMENT_ID']} → "
                               f"{items_df.iloc[i+1]['SHIPMENT_ID']})")
```

### Rozwiązanie

**FIX #1: Upewnij się że sortowanie jest ROSNĄCE**
```python
# wave_planning_service.py:172-175
sorted_df = items_df.sort_values(
    by=['CARDINAL_NR'],
    ascending=[True]  # ✅ ROSNĄCO! 1 → 2 → 3 → ...
)
```

**FIX #2: Wyłącz keep_orders_together dla V1 (Dombek)**
```python
# Gdy używasz algorytmu "Last Aisle" (V1), ZAWSZE używaj pure monotonic:
if self.algorithm.version == "V1":
    keep_orders_together = False  # Force pure monotonic for Dombek
```

---

## 🎯 Priorytetowa Lista Napraw

### 🔴 CRITICAL (Napraw TERAZ)

1. **Fix #2.1: Wyłącz keep_orders_together dla algorytmu V1**
   - Plik: `wave_planning_service.py:354-399` (apply_monotonic_routing)
   - Zmiana: Gdy algorithm="last_aisle", force `keep_orders_together=False`

2. **Fix #2.2: Dodaj ostrzeżenie dla keep_orders_together=True**
   - Komunikat: "WARNING: This may cause backtracking!"

3. **Fix #5: Sprawdź sortowanie w apply_monotonic_routing**
   - Upewnij się że `ascending=True` wszędzie

### ⚠️ HIGH (Napraw w tym sprincie)

4. **Fix #1: Usuń duplikację algorytmu**
   - Decyzja: Config file vs UI selection?
   - Implementacja: Jeden punkt wyboru

5. **Fix #3: Aktualizuj "Current Configuration"**
   - Pokaż aktywną konfigurację (tę użytą do tworzenia fal)

### 🟡 MEDIUM (Następny sprint)

6. **Fix #4: Dodaj priorytetyzację floor locations**
   - Implementacja: Sort by (is_floor DESC, CARDINAL_NR ASC)

---

## 📊 Test Plan

### Test Case #1: Pure Dombek (V1) - No Backtracking

```python
def test_dombek_v1_no_backtracking():
    """Test that V1 algorithm creates valid monotonic routes"""

    planner = WavePlanningService(algorithm_type="last_aisle")

    waves = planner.plan_all_waves(
        enriched_items,
        shipment_summary,
        keep_orders_together=False  # ← MUST be False for V1!
    )

    for wave in waves:
        assert wave['is_valid_route'] == True, \
            f"Wave {wave['wave_id']} has backtracking!"

        # Check monotonic sequence
        cardinals = wave['cardinal_sequence']
        for i in range(len(cardinals) - 1):
            assert cardinals[i] < cardinals[i+1], \
                f"Backtrack: {cardinals[i]} → {cardinals[i+1]}"
```

### Test Case #2: V2 with keep_orders_together - May Have Backtracking

```python
def test_v2_with_keep_orders_can_have_backtracking():
    """Test that keep_orders_together can cause backtracking"""

    planner = WavePlanningService(algorithm_type="range_overlap")

    waves = planner.plan_all_waves(
        enriched_items,
        shipment_summary,
        keep_orders_together=True  # ← May cause backtracking
    )

    # Some waves may be invalid
    invalid_waves = [w for w in waves if not w['is_valid_route']]

    if invalid_waves:
        logger.warning(f"{len(invalid_waves)} waves have backtracking due to "
                      f"keep_orders_together constraint")
```

---

## 📁 Files to Modify

### Priority 1 (CRITICAL)
- `src/liewood_wave_optimizer/wave_planning/wave_planning_service.py`
  - Line 354-399: `apply_monotonic_routing()` - fix keep_orders_together logic
  - Line 163-178: `sort_for_monotonic_routing()` - add warning

### Priority 2 (HIGH)
- `app/admin_ui.py`
  - Line 3024-3030: Fix "Current Configuration" display
  - Line 3035-3060: Remove duplicate algorithm selection

### Priority 3 (MEDIUM)
- `src/liewood_wave_optimizer/wave_planning/wave_planning_service.py`
  - Line 145-178: Add floor location priority in sorting

---

## 🔍 Questions for User

1. **Metoda Dombka - Czy ma być keep_orders_together?**
   - Dokumentacja mówi: "pure monotonic routing"
   - Ale UI ma opcję "Keep Orders Together"
   - **Pytanie:** Czy metoda M. Dombka NAPRAWDĘ wymaga trzymania zamówień razem?

2. **Floor locations - Czy są w Point_0?**
   - Config mówi: "Can exist at any rack level"
   - User mówi: "Są w point zero"
   - **Pytanie:** Czy WSZYSTKIE floor locations są fizycznie przy Point_0?

3. **Algorytm selection - Gdzie powinien być?**
   - Option A: Only in Configuration tab (global setting)
   - Option B: Only in Create Waves tab (per-run setting)
   - **Pytanie:** Która opcja jest preferowana?

---

## 📚 References

1. `docs/specifications/algorithms/WAVE_ALGORITHMS_SPECIFICATION.md` - Specyfikacja algorytmów
2. `src/liewood_wave_optimizer/wave_planning/wave_algorithms.py` - Implementacja algorytmów
3. `src/liewood_wave_optimizer/wave_planning/wave_planning_service.py` - Wave planning service
4. `app/admin_ui.py` - UI implementation
5. `config/sp_class_config.yaml` - Location type configuration

---

## ✅ Next Steps

1. Review this analysis with team
2. Answer the 3 questions above
3. Prioritize fixes
4. Implement critical fixes (#2.1, #2.2, #5)
5. Test with real data
6. Deploy and monitor

---

**Report Generated:** 2025-11-22
**Analyzed by:** Claude Code (Sonnet 4.5)
**Session:** Wave Planning Review
