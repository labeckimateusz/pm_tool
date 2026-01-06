# INSTRUKCJA PROJEKTU: PICKER WAVE OPTIMIZATION - LIEWOOD

## KONTEKST I CEL
System optymalizacji fal pikingowych dla magazynu Liewood (Logwin). 
**Główny KPI**: Minimalizacja dystansu pokonywane przez pikerów w metrach.

## MOJA ROLA (CLAUDE)
- Architekt i główny programista
- Odpowiedzialny za logikę, strukturę kodu, algorytmy
- Współpraca z Google CLI (weryfikacja większego kontekstu)
- User: koordynacja, testowanie, feedback biznesowy

## ZAŁOŻENIA BIZNESOWE
- **1 fala = 1 wózek**: Max 1000L, max 500kg
- **Max wysyłek**: 6 (B2B) lub 20 (B2C)
- **Dwie polityki do porównania**:
  - POLITYKA 1: Rozdzielne fale (jedno- vs wielosztukowe)
  - POLITYKA 2: Konsolidacja (mixed w jednej fali SWC)

## FAZY PROJEKTU (ROUTING CONSTRAINT)

### FAZA 1: Monotoniczny routing (DO WERYFIKACJI)
- **Założenie**: Piker porusza się wyłącznie rosnąco po cardinal_nr (1→2→3→56→102)
- **Algorytm**: M. Dombek (bazowy)
- **Do potwierdzenia**: Czy rzeczywiście taki constraint obowiązuje w magazynie?

### FAZA 2: Rozluźniony routing (BADANIE OPTYMALIZACJI)
- **Testowanie**: Czy pozwolenie na dowolną kolejność (TSP/VRP) da oszczędności?
- **Porównanie**: FAZA 1 vs FAZA 2 - ile metrów zaoszczędzimy?
- **Decyzja biznesowa**: Czy opłaca się zmienić procedury magazynowe?

## ŚRODOWISKO TECHNICZNE
**Aktualne:**
- Ubuntu 25 + Conda + Python 3.12.11
- Dane z plików CSV/XLSX (zrzuty tabel Oracle)
- Połączenie Oracle: implementacja PÓŹNIEJ

**Docelowe (Proxmox):**
- Cron exportuje tabele → `/app/data/raw/`
- Streamlit app czyta pliki
- Wyniki → `/app/data/output/`
- Drugi cron importuje do Oracle

## STACK
```
Python 3.12.11
├── pandas, numpy - dane
├── scipy - spatial, macierze odległości
├── ortools - VRP solver
├── plotly - wizualizacje
├── streamlit - UI
├── openpyxl - Excel
└── loguru, pydantic - utils
```

## STRUKTURA PROJEKTU
```
liewood_wave_optimizer/
├── config/
│   ├── settings.py          # Paths, DATA_FILES mapping
│   └── parameters.py        # Parametry algorytmów
├── data/
│   ├── raw/                 # Zrzuty tabel (gitignore)
│   │   ├── sh_shipments.csv
│   │   ├── sh_shipment_items.csv
│   │   ├── sh_stock.csv
│   │   ├── item_master.xlsx
│   │   └── miejsca_zbiorka.xlsx
│   ├── processed/           # Cache
│   ├── output/              # Wyniki (fale CSV)
│   ├── loaders.py           # FileDataLoader (CSV/XLSX)
│   ├── preprocessors.py     # Agregacja, czyszczenie
│   ├── validators.py        # Walidacja constraints
│   └── converters.py        # WMS lokalizacje → (x,y)
├── optimization/
│   ├── phase1_monotonic.py  # FAZA 1: Algorytm M. Dombek (sequential)
│   ├── phase2_vrp.py        # FAZA 2: VRP/TSP (dowolna kolejność)
│   ├── distance_matrix.py   # Macierz Manhattan
│   ├── algorithm_*.py       # Alternatywne (testing)
│   ├── policy1_solver.py    # Separate waves
│   ├── policy2_solver.py    # Consolidated waves
│   └── metrics.py           # KPI, porównania FAZA1 vs FAZA2
├── visualization/
│   ├── warehouse_map.py     # Mapa magazynu Plotly
│   ├── route_viz.py         # Trasy
│   └── comparison_charts.py # Porównania
├── integration/
│   ├── oracle_writer.py     # Do późniejszej integracji
│   ├── export_csv.py        # Export wyników
│   └── report_generator.py  # Raporty PDF
├── streamlit_app.py
├── tests/
├── requirements.txt
└── .env
```

## KLUCZOWE PROBLEMY

### 1. ROUTING CONSTRAINT (DWUFAZOWE PODEJŚCIE)
**FAZA 1** - Monotoniczny (do weryfikacji w magazynie):
- Piker: 1 → 2 → 3 → 56 → 102 (tylko rosnąco)
- Algorytm: Sekwencyjny (M. Dombek)
- Problem: Grupowanie wysyłek o zbliżonych zakresach cardinal_nr

**FAZA 2** - Rozluźniony (badanie optymalizacji):
- Piker: dowolna kolejność (TSP/VRP)
- Algorytmy: OR-Tools VRP, Genetic, inne
- Cel: Zmierzyć oszczędności vs FAZA 1 → decyzja o zmianie procedur

### 2. KONWERSJA LOKALIZACJI
**Input**: WMS `WW1-12-A-068` + `cardinal_nr` + `sp_class`  
**Output**: Współrzędne (x, y) w metrach  
**Wyzwanie**: Kartonowe (6/moduł) vs paletowe (3/moduł), ta sama numeracja

**Rozwiązanie**:
```python
physical_module = (cardinal_nr - 1) // places_per_module + 1
```

## WORKFLOW OPTYMALIZACJI

### FAZA 1 (Produkcja):
1. **Load** → CSV/XLSX z `data/raw/`
2. **Preprocess** → Agreguj objętości, wagi, lokalizacje
3. **Convert** → WMS → (x,y) współrzędne
4. **Distance Matrix** → Manhattan distance
5. **Policy Selection** → POLITYKA 1 lub 2
6. **Optimize FAZA 1** → Monotoniczny (M. Dombek), sequential grouping
7. **Visualize** → Mapa + trasy
8. **Export** → CSV do `data/output/`

### FAZA 2 (Badanie):
1-5. Jak FAZA 1
6. **Optimize FAZA 2** → VRP/TSP (dowolna kolejność)
7. **Compare** → FAZA 1 vs FAZA 2 metryki
8. **Report** → Oszczędności w metrach, czas, rekomendacje biznesowe

## SPRINTY IMPLEMENTACJI

### Sprint 1: Foundation & Data Loading
- Setup struktury projektu
- `config/settings.py` - paths, DATA_FILES
- `data/loaders.py` - FileDataLoader (CSV/XLSX)
- Testy czytania wszystkich plików

### Sprint 2: Data Preprocessing
- `data/preprocessors.py` - ShipmentPreprocessor
- Agregacja: objętość, waga, lokalizacje per wysyłka
- `data/validators.py` - sprawdzanie constraints

### Sprint 3: Location Conversion ⚠️ KRYTYCZNY
- `data/converters.py` - LocationConverter
- `convert_to_coordinates()` - WMS → (x,y)
- `build_distance_matrix()` - Manhattan
- Scatter plot wizualizacja (debug)
- Testy edge cases (wszystkie z sekcji 12.1 spec)

### Sprint 4: FAZA 1 - Algorytm Monotoniczny
- `optimization/phase1_monotonic.py` - algorytm M. Dombka
- Sequential grouping z constraint rosnącego cardinal_nr
- Testy: różne zestawy wysyłek, edge cases

### Sprint 5: FAZA 2 - Algorytmy VRP/TSP
- `optimization/phase2_vrp.py` - OR-Tools VRP lub alternatywne
- Dowolna kolejność odwiedzin (optymalna trasa)
- Porównanie: czas wykonania vs jakość rozwiązania

### Sprint 6: Porównanie Faz
- `optimization/metrics.py` - szczegółowe KPI
- FAZA 1 vs FAZA 2: metry, czas, oszczędności %
- Raport biznesowy: czy warto zmienić procedury?

### Sprint 7: Polityki
- `optimization/policy1_solver.py` - dla obu faz
- `optimization/policy2_solver.py` - dla obu faz
- Kombinacje: POLITYKA × FAZA (4 scenariusze)

### Sprint 7: Wizualizacje
- `visualization/warehouse_map.py` - Plotly
- `visualization/route_viz.py` - trasy
- `visualization/comparison_charts.py`

### Sprint 8: Streamlit UI
- Struktura stron
- Panel kontrolny (inputs)
- Strony: Mapa, Trasy, Porównanie

### Sprint 9: Eksporty
- `integration/export_csv.py` - format dla Oracle import
- `integration/report_generator.py` - PDF
- Szablon output CSV

### Sprint 10: Integracja Oracle (PÓŹNIEJ)
- `integration/oracle_writer.py`
- Statusy: CR/OK/CF/ER
- Retry mechanism

## CONSTRAINTS (ZAWSZE SPRAWDZAJ!)
1. Objętość: Σ volume_l ≤ 1000L
2. Waga: Σ weight_kg ≤ 500kg
3. Liczba wysyłek: ≤ 6 (B2B) lub ≤ 20 (B2C)
4. Dostępność stocku: 100%
5. Separacja dat: różne shipment_dates → różne fale

## METRYKI SUKCESU
- Redukcja metrów >20% vs baseline
- Czas obliczeń <60s dla 100 wysyłek
- 100% spełnienie constraints
- UI działający
- Stabilność: zero błędów przez tydzień

## DEBUGGING CHECKLIST
**Dziwne współrzędne?**
→ Sprawdź cardinal_nr, sp_class, narysuj scatter plot

**OR-Tools nie znajduje rozwiązania?**
→ Zwiększ time_limit, zmień strategy, zmniejsz dataset

**Fale przekraczają 1000L?**
→ Debug calculate_shipment_volume() per wysyłka

## DANE WEJŚCIOWE
Pliki w `data/raw/`:
- `sh_shipments.csv` - wysyłki
- `sh_shipment_items.csv` - pozycje
- `sh_stock.csv` - stany
- `item_master.xlsx` - wymiary produktów
- `miejsca_zbiorka.xlsx` - mapa lokalizacji

## DANE WYJŚCIOWE
`data/output/`:
- `waves_YYYYMMDD.csv` - nagłówki fal
- `wave_items_YYYYMMDD.csv` - przypisania
- `metrics_YYYYMMDD.json` - KPI
- `report_YYYYMMDD.pdf` - raport

## ZASADY PRACY
1. **Mały krok → test → iteracja**
2. **Dokumentacja na bieżąco** (docstrings, README)
3. **Google CLI dla weryfikacji** większego kontekstu
4. **Pytaj przy niejasności** (nie zakładaj!)
5. **Propozycje kodu z uzasadnieniem**

## REFERENCYJNA SPECYFIKACJA
- Pełna: `picker_optimization_specification.md`
- Quick ref: sekcja 22 (dla Claude)

## NASTĘPNY KROK
Analiza struktury plików CSV/XLSX z `data/raw/` przed rozpoczęciem Sprint 1.

---
**STATUS**: Środowisko gotowe (Conda + Python 3.12.11 + Ubuntu 25)  
**GOTOWY DO**: Analiza danych → Sprint 1 setup
