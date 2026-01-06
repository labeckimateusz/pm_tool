# Przepływ CARDINAL_NR (Numerów Porządkowych) w Aplikacji

**Dokument:** Specyfikacja przepływu danych CARDINAL_NR
**Data utworzenia:** 2025-11-29
**Wersja:** 1.0
**Autor:** Claude Code (na podstawie sesji 2025-11-28)

---

## Wprowadzenie

Niniejszy dokument opisuje kompletny przepływ numerów porządkowych (CARDINAL_NR) w systemie Liewood Wave Optimizer - od źródła danych w systemie WMS, przez konwersję i wzbogacanie, aż do wykorzystania w algorytmach planowania fal i routingu.

**Kluczowe odkrycie z 2025-11-28:** CARDINAL_NR jest **przypisywany operacyjnie przez WMS**, a **NIE obliczany** z fizycznego układu magazynu. To fundamentalna zasada działania systemu.

---

## 1. Źródło Danych: qtest3.xlsx (WMS)

### Skąd się biorą numery porządkowe?

- **CARDINAL_NR jest przypisywany przez system WMS** (Warehouse Management System)
- **NIE jest obliczany** z fizycznego układu magazynu (rząd, regał, półka, miejsce)
- Reprezentuje **operacyjną sekwencję zbierania** dla algorytmu "węża" (snake/zig-zag)
- Wzorzec może być: zig-zag, blokowy, lub niestandardowy - zdefiniowany w WMS

### Przykład z qtest3.xlsx:

```
SP_NR       | CARDINAL_NR | Znaczenie
------------|-------------|----------------------------------------
WW1-03-A-085| 3085        | Rząd 3, miejsce 85, sekwencja operacyjna
WW1-05-A-042| 5042        | Rząd 5, miejsce 42, sekwencja operacyjna
WW1-15-A-020| 15020       | Rząd 15, miejsce 20, sekwencja operacyjna
```

### Cytat od użytkownika (M. Dombek):

> "Cardinal numbers are assigned so the basic snake picking algorithm works. So you assign ordinal numbers to locations. I don't know how they're arranged in the aisle - whether we go zig-zag left-right or left side 3 spots then right side 3 spots."

**Kluczowa informacja:** Wzorzec zbierania (zig-zag vs blokowy) jest **zdefiniowany w danych źródłowych WMS**, nie jest możliwy do obliczenia z layoutu fizycznego.

---

## 2. Konwersja w Admin UI

### Lokalizacja w kodzie

**Plik:** `app/admin_ui.py`
**Linie:** 680-692
**Funkcja:** Konwersja i zapis mapowania lokalizacji

### Proces konwersji

1. Użytkownik uploaduje `qtest3.xlsx` w zakładce "Location Converter" (Admin UI)
2. System konwertuje format SP_NR → LAYOUT_MAIN
3. **CARDINAL_NR jest zachowywany** i zapisywany do `location_mapping.csv`

### Implementacja

```python
# Include CARDINAL_NR if available (essential for M.Dombek routing!)
columns_to_save = ['SP_NR', 'LAYOUT_MAIN']
if 'CARDINAL_NR' in result_df.columns:
    columns_to_save.append('CARDINAL_NR')
    st.info("✅ Including CARDINAL_NR (picking sequence) in mapping")

mapping_df = result_df[columns_to_save].copy()
mapping_df.to_csv(mapping_path, index=False)
```

### Wynik: `data/processed/location_mapping.csv`

```csv
SP_NR,LAYOUT_MAIN,CARDINAL_NR
WW1-03-A-085,WW1/03/A/085,3085
WW1-05-A-042,WW1/05/A/042,5042
WW1-15-A-020,WW1/15/A/020,15020
```

**Ważne:** Ten plik jest kluczowy dla poprawnego działania algorytmów routingu!

---

## 3. Wzbogacanie Danych (Data Enrichment)

### Lokalizacja w kodzie

**Plik:** `src/liewood_wave_optimizer/wave_planning/data_enricher.py`

### Krok 3a: Ładowanie Mapowania

**Linie:** 58-65
**Metoda:** `_load_location_mapping()`

```python
# CRITICAL: Load CARDINAL_NR mapping if available
# This preserves the operational picking sequence (zig-zag, etc.)
if 'CARDINAL_NR' in mapping_df.columns:
    self.cardinal_mapping = dict(zip(mapping_df['SP_NR'], mapping_df['CARDINAL_NR']))
    logger.info(f"✅ Loaded CARDINAL_NR mapping for {len(self.cardinal_mapping)} locations")
else:
    self.cardinal_mapping = {}
    logger.warning("⚠️  CARDINAL_NR not in mapping - will calculate from SP_NR (may be incorrect!)")
```

**Utworzony słownik mapowania:**
```python
{
    'WW1-03-A-085': 3085,
    'WW1-05-A-042': 5042,
    'WW1-15-A-020': 15020,
    # ... dla wszystkich lokalizacji
}
```

### Krok 3b: Wzbogacanie Pozycji

**Linie:** 194-208
**Metoda:** `enrich_with_locations()`

**3-poziomowy priorytet źródeł CARDINAL_NR:**

```python
# Handle CARDINAL_NR - 3 sources in priority order:
# 1. From stock data (if exists) - already loaded
# 2. From location_mapping.csv (if exists) - most reliable!
# 3. Calculate from SP_NR (fallback)

if not has_cardinal_in_stock:
    if hasattr(self, 'cardinal_mapping') and self.cardinal_mapping:
        logger.info("Mapping CARDINAL_NR from location_mapping.csv...")
        enriched['CARDINAL_NR'] = enriched['SP_NR_ORIGINAL'].map(self.cardinal_mapping)

        # For unmapped locations, calculate from SP_NR
        missing_cardinal = enriched['CARDINAL_NR'].isna()
        if missing_cardinal.any():
            enriched.loc[missing_cardinal, 'CARDINAL_NR'] = \
                enriched.loc[missing_cardinal, 'SP_NR'].apply(self.calculate_cardinal_nr)
```

### Hierarchia źródeł (od najlepszego do fallback):

| Priorytet | Źródło | Niezawodność | Kiedy używane |
|-----------|--------|--------------|---------------|
| **1** | Dane magazynowe (stock data) | ⭐⭐⭐ Najlepsza | Jeśli CARDINAL_NR jest w danych wejściowych |
| **2** | location_mapping.csv | ⭐⭐⭐ Zalecana | Dziedziczone z qtest3.xlsx po konwersji |
| **3** | Obliczony z SP_NR | ⚠️ Może być błędny | Tylko gdy brak innych źródeł |

**Zalecenie:** Zawsze używaj źródła poziomu 1 lub 2. Poziom 3 to tylko zabezpieczenie (fallback).

---

## 4. Planowanie Fal (Wave Planning)

### 4a. Batching (Grupowanie wysyłek w fale)

**Pliki:**
- `src/liewood_wave_optimizer/wave_planning/wave_algorithms.py`
- Algorytmy: V1-V6 (Last Aisle, Range Overlap, SEED Savings, Priority Rules, Time Window FFD, Regret)

**Ważne:** Algorytmy batching (grupowanie wysyłek w fale) **NIE używają** ograniczenia CARDINAL_NR.

**Przykład (V1 Last Aisle):**
```python
def assign_shipments_to_waves(self, shipments, constraints):
    # Optimize which shipments group together
    # Based on: aisle overlap, volume, weight, shipment count
    # NO cardinal constraint here!
    # CARDINAL_NR is used LATER in routing, not in batching
    ...
```

**Dlaczego?**
- Batching decyduje **które wysyłki** grupować razem
- Optymalizacja oparta na: nakładaniu się alejek, objętości, wadze
- CARDINAL_NR jest używany **po** utworzeniu fali, podczas routingu

### 4b. Routing (Trasa w obrębie fali)

**Plik:** `src/liewood_wave_optimizer/optimization/phase1_monotonic.py`
**Algorytm:** M. Dombek Monotonic Routing

**Tutaj CARDINAL_NR jest KRYTYCZNY:**

```python
def calculate_route(self, items_df):
    """
    M.Dombek Monotonic Routing Algorithm

    Principle: Visit locations in strictly non-decreasing CARDINAL_NR order
    This ensures picker moves forward through warehouse (no backtracking)
    """
    # Sort by CARDINAL_NR (monotonic routing)
    sorted_items = items_df.sort_values('CARDINAL_NR')

    # Route: 1 → 2 → 3 → ... → 56 (strictly non-decreasing)
    # Allows: equal CARDINAL_NR (same location, multiple items)
    # Forbids: decrease (backtracking)

    return sorted_items
```

### Reguła monotoniczności

CARDINAL_NR musi być **niemalejący** (non-decreasing):

| Sekwencja | Status | Wyjaśnienie |
|-----------|--------|-------------|
| `[1, 2, 2, 3, 5]` | ✅ POPRAWNA | Równe wartości dozwolone (ta sama lokalizacja, wiele produktów) |
| `[1, 2, 3, 5, 6]` | ✅ POPRAWNA | Ściśle rosnąca sekwencja |
| `[1, 3, 2, 5]` | ❌ BŁĄD | Cofanie się (3 > 2) - backtracking! |
| `[5, 4, 3, 2, 1]` | ❌ BŁĄD | Odwrotna kolejność |

**Przykład praktyczny:**
```
CARDINAL_NR: [1042, 2015, 2015, 3085, 5042]
              -----  -----  -----
              Rząd 1 | Rząd 2 (2x ta sama lokalizacja) | Rząd 3 | Rząd 5

✅ Poprawna trasa - picker idzie do przodu, czasem zbiera wiele produktów z tej samej lokalizacji
```

---

## 5. Walidacja Trasy

### Lokalizacja w kodzie

**Plik:** `src/liewood_wave_optimizer/wave_planning/wave_planning_service.py`
**Metoda:** Walidacja sekwencji CARDINAL_NR w fali

### Fix z sesji 2025-11-28

**Problem:** Walidacja odrzucała poprawne trasy z równymi CARDINAL_NR (ta sama lokalizacja, wiele produktów)

**Przed (BŁĄD):**
```python
# Rejected equal CARDINAL_NR (same location, multiple products)
if cardinal_sequence[i] >= cardinal_sequence[i + 1]:  # ❌ WRONG
    violations.append(f"Backtracking at position {i}: {cardinal_sequence[i]} >= {cardinal_sequence[i + 1]}")
```

**Po (POPRAWNE):**
```python
# Allow EQUAL cardinal numbers (same location, multiple products)
# Only flag STRICT DECREASE (backtracking)
if cardinal_sequence[i] > cardinal_sequence[i + 1]:  # ✅ CORRECT
    violations.append(f"Backtracking at position {i}: {cardinal_sequence[i]} > {cardinal_sequence[i + 1]}")
```

### Przykłady walidacji

**Przykład 1: Poprawna trasa (równe wartości)**
```python
cardinal_sequence = [1042, 2015, 2015, 3085]
#                           ↑    ↑
#                    OK - ta sama lokalizacja, 2 produkty

✅ is_valid_route = True
```

**Przykład 2: Błędna trasa (cofanie się)**
```python
cardinal_sequence = [1042, 2015, 1090, 3085]
#                           ↑    ↑
#                    BŁĄD - cofanie się (2015 > 1090)

❌ is_valid_route = False
⚠️  Violation: "Backtracking at position 1: 2015 > 1090"
```

**Przykład 3: Poprawna trasa (ściśle rosnąca)**
```python
cardinal_sequence = [1042, 2015, 3085, 5042]

✅ is_valid_route = True
```

---

## 6. Eksport Fali

### Format wyjściowy CSV

**Efekt końcowy w pliku CSV eksportu fal:**

```csv
wave_id,shipment_id,item_id,SP_NR,CARDINAL_NR,is_valid_route,sequence_position
1,B2B_001,ITEM_1,WW1-05-A-042,5042,True,1
1,B2B_001,ITEM_2,WW1-05-A-042,5042,True,2  ← ta sama lokalizacja (równy CARDINAL_NR)
1,B2B_001,ITEM_3,WW1-15-A-020,15020,True,3 ← monotoniczny wzrost (5042 < 15020)
1,B2B_002,ITEM_4,WW1-20-A-010,20010,True,4
```

### Pola związane z CARDINAL_NR:

| Pole | Typ | Opis |
|------|-----|------|
| `CARDINAL_NR` | int | Operacyjny numer porządkowy z WMS |
| `is_valid_route` | bool | Czy trasa spełnia monotoniczność |
| `sequence_position` | int | Pozycja w sekwencji zbierania (1, 2, 3, ...) |

---

## Kompletny Schemat Przepływu

```
┌─────────────────────────────────────────────────────────────┐
│ 1. ŹRÓDŁO: qtest3.xlsx (WMS)                               │
│    - CARDINAL_NR przypisany operacyjnie                     │
│    - Wzorzec: zig-zag / blokowy / custom                    │
│    - Zdefiniowany w systemie WMS                            │
└────────────────────┬────────────────────────────────────────┘
                     │ Upload w Admin UI
                     ↓
┌─────────────────────────────────────────────────────────────┐
│ 2. KONWERSJA: admin_ui.py (lines 680-692)                  │
│    - SP_NR → LAYOUT_MAIN                                    │
│    - CARDINAL_NR zachowany!                                 │
│    Output: location_mapping.csv                             │
└────────────────────┬────────────────────────────────────────┘
                     │ Saved to data/processed/
                     ↓
┌─────────────────────────────────────────────────────────────┐
│ 3a. ŁADOWANIE: data_enricher.py (lines 58-65)              │
│     - Load location_mapping.csv                             │
│     - Create cardinal_mapping dict                          │
│     - {SP_NR: CARDINAL_NR} dictionary                       │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ↓
┌─────────────────────────────────────────────────────────────┐
│ 3b. WZBOGACANIE: data_enricher.py (lines 194-208)          │
│     Priority sources:                                        │
│     1. From stock data (if exists)                          │
│     2. From location_mapping.csv ← ZALECANE                 │
│     3. Calculate from SP_NR (fallback - may be incorrect)   │
│     Output: enriched DataFrame with CARDINAL_NR              │
└────────────────────┬────────────────────────────────────────┘
                     │ Enriched items
                     ↓
┌─────────────────────────────────────────────────────────────┐
│ 4a. BATCHING: wave_algorithms.py (V1-V6)                   │
│     - Group shipments into waves                            │
│     - Optimize: overlap, volume, weight                     │
│     - NO cardinal constraint here!                          │
│     - CARDINAL_NR used later in routing                     │
└────────────────────┬────────────────────────────────────────┘
                     │ Waves created
                     ↓
┌─────────────────────────────────────────────────────────────┐
│ 4b. ROUTING: phase1_monotonic.py                            │
│     - Sort items by CARDINAL_NR                             │
│     - Monotonic sequence: 1→2→3→...→56                      │
│     - Route: strictly non-decreasing                        │
│     - M.Dombek Monotonic Routing Algorithm                  │
└────────────────────┬────────────────────────────────────────┘
                     │ Routes calculated
                     ↓
┌─────────────────────────────────────────────────────────────┐
│ 5. WALIDACJA: wave_planning_service.py                     │
│    Check: cardinal_sequence[i] > cardinal_sequence[i+1]     │
│    ✅ Allow equal (same location, multiple items)           │
│    ❌ Flag decrease (backtracking)                          │
│    Output: is_valid_route flag                              │
└────────────────────┬────────────────────────────────────────┘
                     │ Validated waves
                     ↓
┌─────────────────────────────────────────────────────────────┐
│ 6. EKSPORT: CSV with CARDINAL_NR sequence                  │
│    - wave_id, shipment_id, CARDINAL_NR, is_valid_route      │
│    - sequence_position for picker execution                 │
│    - Ready for warehouse execution                          │
└─────────────────────────────────────────────────────────────┘
```

---

## Kluczowe Zasady

### ✅ DO (Best Practices):

1. **Zachowuj CARDINAL_NR** z danych źródłowych (qtest3.xlsx)
   - Nie obliczaj na nowo
   - Nie modyfikuj wartości
   - Przekazuj przez wszystkie transformacje

2. **Przekazuj przez wszystkie transformacje** (konwersja → wzbogacanie → routing)
   - `qtest3.xlsx` → `location_mapping.csv` → enriched DataFrame → routing

3. **Używaj do sortowania** w algorytmie M.Dombek (phase1_monotonic)
   - `sort_values('CARDINAL_NR')` dla trasy w fali

4. **Waliduj monotoniczność** (tylko ścisły spadek = błąd)
   - Dozwolone: równe wartości (ta sama lokalizacja)
   - Zabronione: spadek (backtracking)

5. **Priorytetyzuj źródła**
   - Najlepsze: dane magazynowe (jeśli zawierają CARDINAL_NR)
   - Zalecane: `location_mapping.csv`
   - Fallback: obliczenia z SP_NR

### ❌ DON'T (Błędy do unikania):

1. **NIE obliczaj** CARDINAL_NR z fizycznego layoutu
   - CARDINAL_NR nie jest funkcją (rząd, miejsce, półka)
   - Wzorzec jest operacyjny, zdefiniowany w WMS

2. **NIE zakładaj** wzorca zig-zag
   - Może być zig-zag, blokowy, lub niestandardowy
   - Wzorzec jest w danych źródłowych, nie w kodzie

3. **NIE używaj** CARDINAL_NR w algorytmach batching
   - Batching: grupowanie wysyłek (bez CARDINAL_NR)
   - Routing: sortowanie w fali (z CARDINAL_NR)

4. **NIE odrzucaj** równych wartości w walidacji
   - Równe CARDINAL_NR = ta sama lokalizacja, wiele produktów
   - To jest poprawne zachowanie, nie błąd

5. **NIE pomijaj** kolumny CARDINAL_NR w `location_mapping.csv`
   - Ta kolumna jest kluczowa dla poprawnego routingu
   - Bez niej system użyje fallback (może być błędny)

---

## Częste Problemy i Rozwiązania

### Problem 1: Wszystkie trasy B2B_MULTI są invalid

**Objawy:**
- `is_valid_route=False` dla wszystkich fal B2B_MULTI
- Logi pokazują: "Backtracking at position X"

**Diagnoza:**
```bash
# Sprawdź czy location_mapping.csv zawiera CARDINAL_NR
head data/processed/location_mapping.csv

# Powinno być: SP_NR,LAYOUT_MAIN,CARDINAL_NR
# Jeśli brak CARDINAL_NR - to problem!
```

**Rozwiązanie:**
1. Re-upload `qtest3.xlsx` w Admin UI (Location Converter)
2. Sprawdź komunikat: "✅ Including CARDINAL_NR (picking sequence) in mapping"
3. Zweryfikuj `location_mapping.csv` (powinna mieć 3 kolumny)
4. Re-run wave planning

### Problem 2: Walidacja odrzuca poprawne trasy

**Objawy:**
- Trasy są faktycznie monotoniczne, ale są oznaczone jako invalid
- Logi pokazują violations dla równych CARDINAL_NR

**Diagnoza:**
```python
# Sprawdź kod walidacji - powinno być:
if cardinal_sequence[i] > cardinal_sequence[i + 1]:  # ✅ CORRECT

# Nie:
if cardinal_sequence[i] >= cardinal_sequence[i + 1]:  # ❌ WRONG
```

**Rozwiązanie:**
- Fix został dodany w sesji 2025-11-28
- Sprawdź `wave_planning_service.py`
- Użyj `>` zamiast `>=` w walidacji

### Problem 3: CARDINAL_NR jest obliczany zamiast dziedziczony

**Objawy:**
- Logi pokazują: "⚠️ CARDINAL_NR not in mapping - will calculate from SP_NR"
- Trasy działają, ale mogą być suboptymalne

**Diagnoza:**
```bash
# Sprawdź location_mapping.csv
cat data/processed/location_mapping.csv | head

# Sprawdź logi enrichment
grep "CARDINAL_NR" logs/wave_planning.log
```

**Rozwiązanie:**
1. Upewnij się że qtest3.xlsx zawiera kolumnę CARDINAL_NR
2. Re-upload i konwersja w Admin UI
3. Sprawdź że `location_mapping.csv` ma 3 kolumny

### Problem 4: Różne CARDINAL_NR dla tej samej lokalizacji

**Objawy:**
- Ta sama lokalizacja (SP_NR) ma różne CARDINAL_NR w różnych źródłach
- Trasy są niespójne

**Diagnoza:**
```python
# Sprawdź mapping
import pandas as pd
mapping = pd.read_csv('data/processed/location_mapping.csv')
duplicates = mapping[mapping.duplicated('SP_NR', keep=False)]
print(duplicates)
```

**Rozwiązanie:**
- Użyj jednego źródła prawdy (qtest3.xlsx)
- Upewnij się że dane z WMS są spójne
- Re-generuj `location_mapping.csv` z czystych danych

---

## Metryki i Monitoring

### Co monitorować?

1. **Pokrycie mapowania CARDINAL_NR**
   ```python
   # % lokalizacji z CARDINAL_NR z mapping vs calculated
   mapped_count = enriched['CARDINAL_NR'].notna().sum()
   total_count = len(enriched)
   coverage = mapped_count / total_count * 100

   # Target: 100% (wszystkie z mapping)
   ```

2. **Procent valid routes**
   ```python
   # % fal z is_valid_route=True
   valid_waves = waves[waves['is_valid_route'] == True].count()
   total_waves = len(waves)
   valid_pct = valid_waves / total_waves * 100

   # Target: 95%+ (niektóre mogą być invalid z biznesowych powodów)
   ```

3. **Backtracking violations**
   ```python
   # Liczba naruszeń monotoniczności na 1000 pozycji
   violations_per_1000 = (violation_count / total_positions) * 1000

   # Target: <5 per 1000 (bardzo niski wskaźnik)
   ```

### Logi do sprawdzenia

```bash
# Enrichment - sprawdź źródło CARDINAL_NR
grep "CARDINAL_NR" logs/data_enricher.log

# Validation - sprawdź violations
grep "Backtracking" logs/wave_planning.log

# Performance - sprawdź czas routingu
grep "Routing completed" logs/phase1_monotonic.log
```

---

## Akcja Wymagana od Użytkownika

### ⚠️ WAŻNE: Procedura Re-Upload

Aby system działał poprawnie po aktualizacji z 2025-11-28:

#### Krok 1: Re-upload danych źródłowych
1. Otwórz Admin UI (Streamlit): `streamlit run app/admin_ui.py`
2. Przejdź do zakładki "Location Converter"
3. Upload `qtest3.xlsx`
4. Kliknij "Convert Locations"

#### Krok 2: Weryfikacja
```bash
# Sprawdź location_mapping.csv
head data/processed/location_mapping.csv

# Powinno wyświetlić:
# SP_NR,LAYOUT_MAIN,CARDINAL_NR
# WW1-03-A-085,WW1/03/A/085,3085
# ...
```

#### Krok 3: Test wave planning
1. Otwórz User UI: `streamlit run app/user_ui.py`
2. Upload danych shipments i stock
3. Utwórz fale z algorytmem V1 Last Aisle
4. Sprawdź eksport: czy `is_valid_route=True` dla B2B_MULTI?

#### Krok 4: Weryfikacja końcowa
```bash
# Sprawdź logi
grep "Including CARDINAL_NR" logs/admin_ui.log
grep "Loaded CARDINAL_NR mapping" logs/data_enricher.log
grep "is_valid_route=True" logs/wave_export.log
```

---

## Historia Zmian

| Data | Wersja | Autor | Zmiany |
|------|--------|-------|--------|
| 2025-11-28 | 0.9 | Claude Code | Fix walidacji (>= → >) i implementacja dziedziczenia CARDINAL_NR |
| 2025-11-29 | 1.0 | Claude Code | Pełna dokumentacja przepływu CARDINAL_NR |

---

## Powiązane Dokumenty

- `docs/specifications/algorithms/DISTANCE_MATRIX_ALGORITHM_SPEC.md` - Specyfikacja macierzy odległości
- `docs/specifications/features/FEAT-005-phase1-monotonic.md` - Algorytm M.Dombek monotonic routing
- `docs/specifications/features/FEAT-003-location-conversion.md` - Konwersja lokalizacji
- `SESSION_NOTES_2025-11-28_CARDINAL_NR_FIX.md` - Notatki z sesji fix'u
- `CLI/AI_collaboration_logs/SESSION_SUMMARY_2025-11-28_Claude_Code.md` - Pełne podsumowanie sesji

---

## Kontakt i Wsparcie

**Projekt:** Liewood Wave Optimizer
**Organizacja:** Logwin Poland Sp. z o.o.
**Team:**
- Konrad (Product Owner)
- Mateusz Łabęcki (Developer)
- Łukasz (QA/Testing)
- M. Dombek (Algorithm Design)

**Dla pytań technicznych:** Zobacz `docs/guides/DEVELOPER_GUIDE.md`

---

**Koniec dokumentu**
