# Quick Reference - Wszystkie Algorytmy Wave Planning

**Aktualizacja:** 2025-12-12
**Status:** ✅ Kompletna lista wszystkich algorytmów

---

## 📊 Szybka Odpowiedź

**System ma 9 algorytmów wave planning + 1 post-optimizer = łącznie 10 algorytmów optymalizacyjnych**

---

## 📋 Lista Wszystkich Algorytmów

### 1️⃣ **V1: Last Aisle**
- **Kod:** `last_aisle`
- **Autor:** M. Dombek
- **Plik:** `src/liewood_wave_optimizer/optimization/wave_algorithms.py`
- **Ranking:** 🥈 **2. miejsce** (3317.2m)
- **Strategia:** Sortuj według max(AISLE_NR), grupuj chciwie

### 2️⃣ **V2: Cardinal Range Overlap**
- **Kod:** `range_overlap`
- **Autor:** Claude AI
- **Plik:** `src/liewood_wave_optimizer/optimization/wave_algorithms.py`
- **Ranking:** ⭐⭐⭐ Średni (3873.9m)
- **Strategia:** Minimalizuj SPAN + bonus za overlap

### 3️⃣ **V2b: Range Overlap (Best Fit)**
- **Kod:** `range_overlap` z `use_best_fit=True`
- **Autor:** Claude AI
- **Plik:** `src/liewood_wave_optimizer/optimization/wave_algorithms.py`
- **Ranking:** ⭐⭐⭐ Średni (3873.9m)
- **Strategia:** Jak V2, ale wybiera najlepsze dopasowanie zamiast sekwencyjnego

### 4️⃣ **V2m: Distance-Aware Range**
- **Kod:** `distance_aware_range`
- **Autor:** Claude AI (2025-12-01)
- **Plik:** `src/liewood_wave_optimizer/optimization/wave_algorithms.py`
- **Ranking:** ⭐⭐⭐ Średni (3873.9m)
- **Strategia:** V2 + prawdziwe metry z distance_matrix

### 5️⃣ **V2c: Distance-Aware**
- **Kod:** `distance_aware`
- **Autor:** Claude AI
- **Plik:** `src/liewood_wave_optimizer/optimization/wave_algorithms.py`
- **Ranking:** ⭐⭐⭐ Średni (3873.9m)
- **Strategia:** Bezpośrednia optymalizacja dystansu

### 6️⃣ **V3: SEED Savings**
- **Kod:** `seed_savings`
- **Autor:** Claude AI (Clarke & Wright 1964)
- **Plik:** `src/liewood_wave_optimizer/optimization/wave_algorithms.py`
- **Ranking:** ⭐⭐⭐ Średni (3873.9m)
- **Strategia:** Klasyczna heurystyka Savings

### 7️⃣ **V4: Priority Rules** 🏆
- **Kod:** `priority_rules`
- **Autor:** M. Dombek
- **Plik:** `src/liewood_wave_optimizer/optimization/wave_algorithms.py`
- **Ranking:** 🥇 **ZWYCIĘZCA** (3168.2m)
- **Strategia:** Regułowy algorytm z priorytetami biznesowymi
- **✅ ZALECANY JAKO DOMYŚLNY**

### 8️⃣ **V5: Time Window FFD**
- **Kod:** `time_window_ffd`
- **Autor:** Claude AI
- **Plik:** `src/liewood_wave_optimizer/optimization/wave_algorithms.py`
- **Ranking:** ⭐⭐⭐ Średni (3873.9m)
- **Strategia:** First Fit Decreasing z oknami czasowymi

### 9️⃣ **V6: Regret Look-Ahead**
- **Kod:** `regret_lookahead`
- **Autor:** Claude AI
- **Plik:** `src/liewood_wave_optimizer/optimization/wave_algorithms.py`
- **Ranking:** ⭐⭐⭐ Średni (3873.9m)
- **Strategia:** Regret-based insertion (wybieraj co najbardziej żałujesz nie wybrać)

### 🔟 **ILS: Iterated Local Search** (Post-Optimizer)
- **Kod:** `ILSOptimizer`
- **Autor:** Claude AI (2025-12-01)
- **Plik:** `src/liewood_wave_optimizer/optimization/ils_optimizer.py`
- **Typ:** Post-processing optimizer dla dowolnego algorytmu
- **Strategia:** Local search (swap, relocate) przez timeout (default 5s)
- **Status:** ⏳ Nie zbenchmarkowany jeszcze

---

## 🎯 Które Algorytmy Są Dostępne w UI?

**Zakładka:** `Wave Planning & Optimization` → `Create Waves` → Algorithm dropdown

Wszystkie 9 algorytmów (V1-V6, V2b, V2m, V2c) są dostępne w UI do wyboru.

---

## 🏆 Ranking (Test: 26 shipments, 263 items)

1. 🥇 **V4 (Priority Rules)** - 3168.2m - **NAJLEPSZY!**
2. 🥈 **V1 (Last Aisle)** - 3317.2m - **Dobry backup**
3. ⭐⭐⭐ **V2-V6, V2b, V2c, V2m** - 3873.9m - **Średnie**

---

## 📁 Lokalizacje w Kodzie

### Główne implementacje:
- **9 algorytmów wave planning:** `src/liewood_wave_optimizer/optimization/wave_algorithms.py`
- **ILS post-optimizer:** `src/liewood_wave_optimizer/optimization/ils_optimizer.py`
- **Policy solvers:**
  - `src/liewood_wave_optimizer/optimization/policy1_solver.py`
  - `src/liewood_wave_optimizer/optimization/policy2_solver.py`

### UI:
- **Selection dropdown:** `app/ui/tabs/wave_planning_tab.py` (linia ~329)

### Dokumentacja:
- **Kompletna specyfikacja:** `docs/02-specifications/algorithms/ALL_WAVE_ALGORITHMS.md`
- **Benchmark results:** `docs/02-specifications/algorithms/ALL_WAVE_ALGORITHMS.md` (linia 9-28)
- **Algorytm mapping:** `docs/02-specifications/features/ALGORITHM_MAPPING.md`

---

## 💡 Która Wersja Algorytmu Używać?

### Dla Produkcji:
```python
algorithm_type = 'priority_rules'  # V4 - najlepszy wynik (3168.2m)
```

### Dla Backupu:
```python
algorithm_type = 'last_aisle'  # V1 - prosty, szybki (3317.2m)
```

### Dla Eksperymentów:
```python
algorithm_type = 'distance_aware_range'  # V2m - wymaga walidacji z większymi danymi
```

---

## 🔍 Szybkie Wyszukiwanie w Kodzie

### Znalezienie wszystkich algorytmów:
```bash
grep -r "class.*Algorithm" src/liewood_wave_optimizer/optimization/wave_algorithms.py
```

### Lista klas:
- `LastAisleAlgorithm` (V1)
- `RangeOverlapAlgorithm` (V2, V2b)
- `DistanceAwareRangeOverlapAlgorithm` (V2m)
- `DistanceAwareAlgorithm` (V2c)
- `SeedSavingsAlgorithm` (V3)
- `PriorityRulesAlgorithm` (V4) 🏆
- `TimeWindowFFDAlgorithm` (V5)
- `RegretLookAheadAlgorithm` (V6)

### Post-optimizer:
- `ILSOptimizer` (ILS)

---

## 📚 Dodatkowe Dokumenty

- **ALL_WAVE_ALGORITHMS.md** - Kompletna specyfikacja z benchmarkami
- **WAVE_ALGORITHMS_SPECIFICATION.md** - Szczegółowy opis V1-V6
- **ALGORITHM_MAPPING.md** - Mapping nazw algorytmów do kodu
- **TIME_CONSTRAINED_ROUTING.md** - Time-constrained routing
- **CARDINAL_NR_FLOW.md** - Przepływ numerów porządkowych

---

**Pytania?**
- Jakie algorytmy są dostępne? → **9 algorytmów + 1 post-optimizer = 10 razem**
- Który jest najlepszy? → **V4 (Priority Rules) - 3168.2m 🏆**
- Gdzie są w kodzie? → **src/liewood_wave_optimizer/optimization/wave_algorithms.py**
- Który używać? → **V4 (priority_rules) dla produkcji**
