# Claude Code - Liewood Wave Optimizer Setup

## Przekaż to Claude Code:

```
Witaj Claude Code! Przygotowuję projekt optymalizacji fal pikingowych dla magazynu Liewood.

ŚRODOWISKO:
- Conda environment: 'picker_optimization' (już istnieje)
- Python 3.12.11, Ubuntu 25
- Przed rozpoczęciem: conda activate picker_optimization
- Sprawdź: echo $CONDA_DEFAULT_ENV (powinno pokazać picker_optimization)

KONTEKST:
- Projekt: liewood_wave_optimizer
- Fazy: FAZA 1 (monotoniczny routing) vs FAZA 2 (VRP/TSP)
- Dane z CSV/XLSX (Oracle później)
- Struktura już istnieje: folder 'specification/' z dokumentacją

ZADANIE 1 - STRUKTURA PROJEKTU:

Stwórz kompletną strukturę:

liewood_wave_optimizer/
├── config/
│   ├── __init__.py
│   ├── settings.py          # Paths, DATA_FILES, WAREHOUSE_CONFIG
│   └── parameters.py        # PHASE1_PARAMS, PHASE2_PARAMS, policies
├── data/
│   ├── __init__.py
│   ├── raw/                 # .gitkeep tylko
│   ├── processed/           # .gitkeep tylko
│   ├── output/              # .gitkeep tylko
│   ├── loaders.py           # FileDataLoader class
│   ├── preprocessors.py     # ShipmentPreprocessor class
│   ├── validators.py        # Constraint validation
│   └── converters.py        # LocationConverter (WMS → x,y)
├── optimization/
│   ├── __init__.py
│   ├── phase1_monotonic.py  # Sequential algorithm (M. Dombek)
│   ├── phase2_vrp.py        # VRP/TSP solver
│   ├── distance_matrix.py   # Manhattan distance
│   ├── policy1_solver.py    # Separate waves
│   ├── policy2_solver.py    # Consolidated waves
│   └── metrics.py           # KPI calculations
├── visualization/
│   ├── __init__.py
│   ├── warehouse_map.py     # Plotly warehouse map
│   ├── route_viz.py         # Route visualization
│   └── comparison_charts.py # Phase comparison charts
├── integration/
│   ├── __init__.py
│   ├── oracle_writer.py     # Future: write to Oracle
│   ├── export_csv.py        # Export results
│   └── report_generator.py  # PDF reports
├── tests/
│   ├── __init__.py
│   ├── test_loaders.py
│   ├── test_preprocessors.py
│   └── test_converters.py
├── streamlit_app.py         # Main UI
├── requirements.txt
├── .gitignore
├── .env.example
└── README.md

ZADANIE 2 - KLUCZOWE PLIKI:

1. config/settings.py - zdefiniuj:
   - DATA_FILES mapping (7 plików CSV/XLSX)
   - WAREHOUSE_CONFIG (1000L, 500kg, max shipments)
   - LOCATION_CONFIG (places_per_module, dimensions)

2. requirements.txt:
   pandas>=2.0, numpy>=1.24, scipy>=1.11, ortools>=9.8,
   plotly>=5.18, streamlit>=1.30, openpyxl>=3.1,
   loguru>=0.7, pydantic>=2.0, python-dotenv>=1.0, pytest>=7.4

3. data/loaders.py - klasa FileDataLoader z metodami:
   - load_shipments(), load_shipment_items(), load_stock()
   - load_item_master(), load_locations_map()
   - load_all_data() helper

4. .gitignore - ignoruj:
   data/raw/*, data/processed/*, data/output/*
   __pycache__/, *.pyc, .env, *.log

5. README.md - podstawowa dokumentacja projektu

CONSTRAINTS WAŻNE:
- Max 1000L per wave, max 500kg
- B2C: max 20 shipments, B2B: max 6
- FAZA 1: tylko rosnące cardinal_nr (1→2→3→56)
- FAZA 2: dowolna kolejność (VRP optimization)

Na razie tylko szkielety klas z docstringami - logika biznesowa przyjdzie po analizie danych w poniedziałek.

Czy możesz to zrealizować?
```

## Po utworzeniu struktury zapytaj Claude Code:

```
Sprawdź czy wszystko się utworzyło poprawnie:
1. Zlicz pliki Python (powinno być ~25)
2. Pokaż drzewo katalogów (tree command)
3. Sprawdź czy requirements.txt ma wszystkie biblioteki
4. Validate Python syntax we wszystkich plikach

Następnie przygotuj się na Sprint 1 - będziemy analizować strukturę danych CSV/XLSX.
```
