# Kompletna Specyfikacja Wszystkich Algorytmów Wave Planning

**Wersja:** 2.0  
**Data:** 2025-12-01  
**Status:** ✅ Kompletny przegląd wszystkich 9 algorytmów

---

## 📊 Szybkie Porównanie (Benchmark Results)

**Test Data:** 26 shipments, 263 items

| Algorytm | Kod | Wersja | Fale | Dystans Total | Avg Util | Czas |
|----------|-----|--------|------|---------------|----------|------|
| **🥇 Priority Rules** | `priority_rules` | V4 | 6 | **3168.2m** | 40.8% | 39ms |
| **🥈 Last Aisle** | `last_aisle` | V1 | 6 | **3317.2m** | 40.8% | 37ms |
| Range Overlap (Best Fit) | `range_overlap` (best_fit=True) | V2b | 7 | 3873.9m | 35.0% | 40ms |
| Range Overlap | `range_overlap` | V2 | 7 | 3873.9m | 35.0% | 40ms |
| Distance-Aware Range | `distance_aware_range` | V2m | 7 | 3873.9m | 35.0% | 41ms |
| Distance-Aware | `distance_aware` | V2c | 7 | 3873.9m | 35.0% | 41ms |
| SEED Savings | `seed_savings` | V3 | 7 | 3873.9m | 35.0% | 41ms |
| Time Window FFD | `time_window_ffd` | V5 | 7 | 3873.9m | 35.0% | 41ms |
| Regret Look-Ahead | `regret_lookahead` | V6 | 7 | 3873.9m | 35.0% | 40ms |

**Wnioski:**
- **M. Dombek algorithms (V1, V4) są NAJLEPSZE!** 🏆
- V4 najlepszy (3168.2m), V1 drugi (3317.2m)
- Wszystkie algorytmy V2+ mają identyczny wynik (3873.9m) na małym zbiorze testowym

---

## Ograniczenia Fundamentalne

### Monotoniczny Routing (Wymaganie M. Dombek)
Piker **MUSI** poruszać się po magazynie w kolejności **rosnących numerów porządkowych** (CARDINAL_NR):
- ❌ Brak optymalizacji trasy w ramach fali (nie TSP)
- ✅ Trasa jest **z góry narzucona** przez numery porządkowe
- ❌ Żadnego backtrackingu (cofania się)

### Problem Optymalizacyjny
Optymalny **podział zamówień na fale** (Set Partitioning):
- Minimalizować sumę dystansów wszystkich fal
- Respektować ograniczenia objętości/wagi/liczby zamówień
- Respektować daty wysyłki (priorytet biznesowy)

---

## V1: Last Aisle (M. Dombek) - 🥈 DRUGI NAJLEPSZY

**Kod:** `last_aisle`  
**Klasa:** `LastAisleAlgorithm`  
**Wynik:** 3317.2m (6 fal) - **Drugi najlepszy!**

### Strategia
1. Dla każdego zamówienia oblicz `LAST_AISLE = max(AISLE_NR)`
2. Sortuj zamówienia rosnąco według `(LAST_AISLE, SHIPMENT_ID)`
3. Grupuj chciwie sekwencyjnie:
   - Dodaj kolejne zamówienie do bieżącej fali
   - Jeśli przekroczone limity (volume/weight/count), zamknij falę i zacznij nową

### Kod
```python
def sort_shipments(self, shipments):
    return sorted(shipments, key=lambda s: (s.max_aisle, s.shipment_id))
```

### Zalety
- ✅ Bardzo prosty i szybki (37ms)
- ✅ Nie wymaga szczegółowej mapy magazynu
- ✅ Łatwy w debugowaniu
- ✅ **Praktycznie najlepszy wynik!** (tylko 4.7% gorszy od V4)

### Wady
- ❌ Ignoruje początek trasy (tylko MAX_AISLE)
- ❌ Ignoruje produkty w alejkach pośrednich
- ❌ Nie optymalizuje rzeczywistego dystansu

### Kiedy Używać
✅ Jako baseline - jeśli inne algorytmy nie dają poprawy  
✅ Gdy priorytet to szybkość (37ms)  
✅ Gdy brak distance matrix

---

## V2: Cardinal Range Overlap - ŚREDNI

**Kod:** `range_overlap`  
**Klasa:** `RangeOverlapAlgorithm`  
**Wynik:** 3873.9m (7 fal)

### Strategia
Optymalizuj **zakres kardynalny** całej fali, minimalizując `SPAN`:

1. Sortuj zamówienia według `MIN_CARDINAL` (początek trasy)
2. Dla każdego zamówienia oblicz koszt dodania do fali:
   ```python
   span_increase = new_span - current_span
   overlap = cardinal_range_overlap(wave, shipment)
   cost = span_increase - (overlap_weight * overlap)
   ```
3. Dodaj zamówienie jeśli mieści się w limitach

### Kod
```python
def calculate_addition_cost(self, shipment, wave_metrics):
    current_span = wave_metrics.max_cardinal - wave_metrics.min_cardinal
    new_span = max(wave_metrics.max_cardinal, shipment.max_cardinal) - \
               min(wave_metrics.min_cardinal, shipment.min_cardinal)
    
    span_increase = new_span - current_span
    overlap = self._calculate_overlap(wave_metrics, shipment)
    
    return span_increase - (self.overlap_weight * overlap)
```

### Zalety
- ✅ Uwzględnia pełny zakres trasy (MIN + MAX)
- ✅ Bonus za overlap (produkty wspólne)

### Wady
- ❌ Span ≠ rzeczywisty dystans
- ❌ Gorszy od V1 (3873.9m vs 3317.2m)

---

## V2b: Range Overlap (Best Fit) - ŚREDNI

**Kod:** `range_overlap` z opcją `use_best_fit=True`  
**Klasa:** `RangeOverlapAlgorithm`  
**Wynik:** 3873.9m (7 fal)

### Strategia
Wariant V2, który **wybiera najlepsze dopasowanie** zamiast sekwencyjnie:

1. Sortuj zamówienia według `MIN_CARDINAL`
2. Dla każdej fali:
   - Jeśli fala pusta: weź pierwsze zamówienie
   - Jeśli fala niepusta: wybierz zamówienie z **NAJNIŻSZYM kosztem** dodania
3. Sprawdź limity i dodaj

### Różnica vs V2
- **V2:** Sekwencyjne dodawanie (pierwsze pasujące)
- **V2b:** Wybór najlepszego z pozostałych (min cost)

### Zalety
- ✅ Lepsza optymalizacja niż V2 (teoret.)

### Wady
- ❌ Identyczny wynik jak V2 na test data (3873.9m)
- ❌ Wolniejszy (więcej obliczeń)

---

## V2m: Distance-Aware Range (NEW!) - ŚREDNI

**Kod:** `distance_aware_range`  
**Klasa:** `DistanceAwareRangeOverlapAlgorithm`  
**Wynik:** 3873.9m (7 fal) - **Jak na razie bez poprawy**

### Strategia
Rozszerzenie V2 z **PRAWDZIWYMI METRAMI** z macierzy odległości:

1. Sortuj zamówienia według `MIN_CARDINAL`
2. Oblicz koszt dodania używając **distance_matrix**:
   ```python
   current_distance = distance_matrix.calculate_route_distance(current_locations)
   new_distance = distance_matrix.calculate_route_distance(combined_locations)
   distance_increase = new_distance - current_distance
   
   shared_locations = current_locations ∩ shipment_locations
   overlap_bonus = len(shared_locations) * 10.0
   
   cost = distance_increase - (overlap_weight * overlap_bonus)
   ```
3. Fallback do V2 span cost jeśli brak distance_matrix

### Zalety
- ✅ Używa prawdziwych metrów zamiast SPAN
- ✅ Uwzględnia layout magazynu (korytarze, blokady)
- ✅ Automatic fallback do V2

### Wady
- ❌ **Obecnie 0.0% poprawy** nad V2 (3873.9m)
- ❌ Wymaga pre-built distance matrix
- ❌ Wolniejszy (41ms vs 40ms)

### Dlaczego Brak Poprawy?
- Test data za małe (26 shipments)
- Może fallback do span cost?
- Wymaga testów z większymi danymi produkcyjnymi

### Kiedy Używać
⏳ **Czeka na weryfikację** z większym zbiorem danych  
✅ Gdy distance matrix dostępna  
❌ Nie polecany obecnie (brak przewagi)

---

## V2c: Distance-Aware - ŚREDNI

**Kod:** `distance_aware`  
**Klasa:** `DistanceAwareAlgorithm`  
**Wynik:** 3873.9m (7 fal)

### Strategia
Bezpośrednia optymalizacja dystansu bez span:

1. Sortuj zamówienia według `MIN_CARDINAL`
2. Oblicz koszt dodania jako **rzeczywisty wzrost dystansu**:
   ```python
   if distance_matrix:
       cost = distance_increase_in_meters
   else:
       cost = span_increase  # fallback
   ```

### Różnica vs V2m
- **V2c:** Tylko dystans
- **V2m:** Dystans + overlap bonus

### Zalety
- ✅ Prostsza logika niż V2m

### Wady
- ❌ Identyczny wynik jak V2/V2m (3873.9m)

---

## V3: SEED Savings - ŚREDNI

**Kod:** `seed_savings`  
**Klasa:** `SeedSavingsAlgorithm`  
**Wynik:** 3873.9m (7 fal)

### Strategia
SEED (Sequential Enhancement by Efficient Dispatch) - klasyczny heurystyka Savings:

1. Oblicz "savings" dla każdej pary zamówień:
   ```python
   savings(i, j) = dist(depot, i) + dist(depot, j) - dist(i, j)
   ```
2. Sortuj pary według savings (malejąco)
3. Łącz pary z największym savings do wspólnych fal

### Zalety
- ✅ Klasyczna heurystyka (Clarke & Wright 1964)
- ✅ Teoretycznie optymalna dla VRP

### Wady
- ❌ Identyczny wynik jak V2 (3873.9m)
- ❌ Wolniejszy (41ms)

---

## V4: Priority Rules (M. Dombek) - 🥇 ZWYCIĘZCA!

**Kod:** `priority_rules`  
**Klasa:** `PriorityRulesAlgorithm`  
**Wynik:** 3168.2m (6 fal) - **NAJLEPSZY!** 🏆

### Strategia
Regułowy algorytm z priorytetami biznesowymi:

1. **Sortowanie wielopoziomowe:**
   ```python
   priority = (
       ship_date,          # 1. Data wysyłki (pilne pierwsze)
       -priority_score,    # 2. Priorytet biznesowy (wyższy lepszy)
       min_cardinal,       # 3. Lokalizacja początkowa
       shipment_id         # 4. Stabilność sortowania
   )
   ```

2. **Priority Score:**
   ```python
   score = 0
   if is_urgent: score += 100
   if is_b2b: score += 50
   if is_vip_customer: score += 30
   score += density * 10  # Gęstość lokalizacji
   ```

3. Grupuj chciwie według priorytetu

### Kod
```python
def sort_shipments(self, shipments):
    def priority_key(s):
        priority_score = 0
        if s.is_urgent:
            priority_score += 100
        if s.order_type == 'B2B':
            priority_score += 50
        priority_score += s.density * 10
        
        return (
            s.ship_date,
            -priority_score,
            s.min_cardinal,
            s.shipment_id
        )
    
    return sorted(shipments, key=priority_key)
```

### Zalety
- ✅ **NAJLEPSZY WYNIK!** (3168.2m)
- ✅ Respektuje priorytety biznesowe
- ✅ Tylko 6 fal (vs 7 dla V2+)
- ✅ Szybki (39ms)
- ✅ Łatwy do modyfikacji reguł

### Wady
- ❌ Wymaga konfiguracji reguł biznesowych
- ❌ Może wymagać tuningu score'ów

### Kiedy Używać
✅ **ZALECANY JAKO DOMYŚLNY!**  
✅ Gdy priorytet to wynik (najlepszy dystans)  
✅ Gdy dostępne dane o pilności/VIP

### Dlaczego Wygrywa?
1. **Priorytet biznesowy** grupuje podobne zamówienia
2. **Data wysyłki** natural clustering
3. **Density bonus** preferuje gęste fale
4. Kombinacja reguł > czysty greedy

---

## V5: Time Window FFD - ŚREDNI

**Kod:** `time_window_ffd`  
**Klasa:** `TimeWindowFFDAlgorithm`  
**Wynik:** 3873.9m (7 fal)

### Strategia
FFD (First Fit Decreasing) z oknami czasowymi:

1. Grupuj zamówienia według `ship_date`
2. W każdej grupie:
   - Sortuj zamówienia według rozmiaru (malejąco)
   - Zastosuj FFD: dodaj do pierwszej fali gdzie się zmieści

### Kod
```python
def sort_shipments(self, shipments):
    return sorted(
        shipments,
        key=lambda s: (s.ship_date, -s.total_volume, s.min_cardinal)
    )
```

### Zalety
- ✅ Respektuje okna czasowe (ship_date)
- ✅ FFD = dobra utilization

### Wady
- ❌ Identyczny wynik jak V2 (3873.9m)
- ❌ Nie optymalizuje dystansu

---

## V6: Regret Look-Ahead - ŚREDNI

**Kod:** `regret_lookahead`  
**Klasa:** `RegretLookAheadAlgorithm`  
**Wynik:** 3873.9m (7 fal)

### Strategia
"Regret-based insertion" - wybieraj zamówienie, które **najbardziej żałujesz** nie dodać teraz:

1. Sortuj zamówienia według `MIN_CARDINAL`
2. Dla każdego zamówienia oblicz "regret":
   ```python
   best_cost = min(cost dla wszystkich fal)
   second_best_cost = 2nd min(cost dla wszystkich fal)
   regret = second_best_cost - best_cost
   ```
3. Wybierz zamówienie z **największym regret**
4. Dodaj do fali z najniższym kosztem

### Kod
```python
def calculate_regret(self, shipment, waves):
    costs = [self.calculate_cost(shipment, wave) for wave in waves]
    costs_sorted = sorted(costs)
    
    if len(costs_sorted) >= 2:
        regret = costs_sorted[1] - costs_sorted[0]
    else:
        regret = costs_sorted[0]
    
    return regret
```

### Zalety
- ✅ Look-ahead (nie greedy myopic)
- ✅ Teoretycznie lepsza optymalizacja

### Wady
- ❌ Identyczny wynik jak V2 (3873.9m)
- ❌ Wolniejszy (więcej obliczeń)

---

## ILS: Iterated Local Search (Post-Optimizer)

**Kod:** `ILSOptimizer` (osobna klasa, nie algorytm)  
**Moduł:** `ils_optimizer.py`  
**Status:** ⏳ Nie zbenchmarkowany

### Strategia
Post-processing optimizer dla **dowolnego** algorytmu:

1. Weź fale wygenerowane przez V1/V2/V3/V4/V5/V6
2. Uruchom local search przez timeout (default 5s):
   - **Swap:** Zamień zamówienia między 2 falami
   - **Relocate:** Przenieś zamówienie do innej fali
3. Akceptuj ruch jeśli zmniejsza total distance
4. Sprawdź constraints (volume/weight/count) po każdym ruchu
5. Early stopping jeśli brak poprawy przez 50 iteracji

### Kod
```python
ils = ILSOptimizer(distance_matrix, timeout_sec=5.0)
optimized_waves = ils.optimize(initial_waves)

stats = ils.get_stats()
# {'iterations': 187, 'swaps_accepted': 15, 'total_improvement_m': 432.0}
```

### Oczekiwana Poprawa
- **8-12%** redukcja dystansu (claim z research)
- **B2B waves (6 shipments):** ILS bardzo efektywny
- **B2C waves (20 shipments):** Ograniczona korzyść

### Zalety
- ✅ Działa z każdym algorytmem (V1-V6)
- ✅ Respektuje constraints
- ✅ Statistics tracking

### Wady
- ❌ Wymaga distance matrix
- ❌ Dodaje +5s processing time
- ❌ Stochastyczny (różne wyniki)
- ❌ **Nie zbenchmarkowany jeszcze!**

### Kiedy Używać
✅ B2B waves (małe, 6 shipments)  
✅ Offline/batch planning  
✅ Gdy distance_matrix dostępna  
❌ B2C waves (duże, 20 shipments)  
❌ Real-time wave creation

---

## Podsumowanie i Rekomendacje

### 🏆 Ranking Algorytmów (Test Data: 26 shipments)

1. **V4 (Priority Rules)** - 3168.2m ⭐⭐⭐⭐⭐ **ZALECANY!**
2. **V1 (Last Aisle)** - 3317.2m ⭐⭐⭐⭐ **Dobry backup**
3. **V2-V6** - 3873.9m ⭐⭐⭐ **Średnie**

### 📋 Wybór Algorytmu

**Dla Produkcji (ZALECANY):**
```yaml
algorithm_type: 'priority_rules'  # V4 - najlepszy wynik
```

**Dla Backupu (jeśli V4 ma problem):**
```yaml
algorithm_type: 'last_aisle'  # V1 - prosty i szybki
```

**Dla Eksperymentów (większe dane):**
```yaml
algorithm_type: 'distance_aware_range'  # V2m - czeka na walidację
post_optimization:
  use_ils: true  # ILS - zbenchmarkować!
  ils_timeout_sec: 5.0
```

### ⚠️ Dalsze Testy Wymagane

1. **V2m:** Test z większym zbiorem danych (100+ shipments)
2. **ILS:** Benchmark z V4 + ILS
3. **V4:** Analiza dlaczego wygrywa (dokumentacja strategii)

---

**Autorzy:**
- Algorytmy V1, V4: M. Dombek (🏆 zwycięzca!)
- Algorytmy V2, V2b, V2c, V3, V5, V6: Claude AI
- Algorytmy V2m, ILS: Claude AI (2025-12-01)

**Data benchmarku:** 2025-12-01  
**Test data:** 26 shipments, 263 items, 6 B2C + 9 B2B
