# Plan Pracy - 13 Października 2025
# Picker Optimization Project - Sprint 1: Data Analysis

**Projekt:** Liewood Wave Optimizer
**GLPI:** 20749
**Sprint:** 1 - Data Analysis & Loading
**Data:** 2025-10-13 (Poniedziałek)

---

## 🎯 Główny Cel Dnia

Zebrać i przeanalizować dane z WMS, zaimplementować konwersję lokalizacji z uwzględnieniem stref kartonowych i paletowych, oraz dystansu od stacji pakowania.

---

## 📋 FAZA 1: PORANEK (2-3h) - Zbieranie Danych

### ✅ Zadanie 1.1: Email do Arkadiusza Sobczyka

**Priorytet:** ⭐⭐⭐ WYSOKI
**Czas:** 15 min

**Email do wysłania:**

```
Temat: Picker Optimization - Potrzebne dane do testów

Cześć Arek,

Do projektu optymalizacji tras pickerów potrzebuję od Ciebie następujących
danych z WMS (najlepiej z ostatnich 7 dni):

PRIORYTET WYSOKI - Potrzebne dzisiaj:

1. Lista wszystkich lokalizacji z WMS (locations_master.csv):
   SELECT
       location_id,
       location_code,           -- np. "12-03-A"
       aisle_nr,                -- 1-17
       module_nr,               -- 1-27 (lub mniej dla kartonowych)
       level_nr,                -- A, B, C, D, E
       side,                    -- LEFT/RIGHT
       cardinal_nr,             -- ⭐ KLUCZOWE - numer kardynalny (68, 67, 66...)
       location_type,           -- ⭐ PICK_CARTON, PICK_PALLET, BULK, RESERVE
       location_class,
       zone_code,
       active_flag
   FROM wms_locations
   WHERE active_flag = 'Y'
   ORDER BY aisle_nr, cardinal_nr DESC;

2. Klasy lokacji (location_classes.csv):
   SELECT
       location_class_id,
       class_code,
       class_name,
       zone_type,               -- CARTON, PALLET, BULK
       max_module_nr,           -- ⭐ Do którego modułu sięga (15 vs 27)
       storage_type,
       pick_priority,
       description
   FROM location_classes;

3. Przykładowe zlecenia z lokalizacjami (shipment_items_sample.csv):
   SELECT
       si.shipment_id,
       si.line_id,
       si.item_id,
       si.quantity,
       si.location_code,
       l.aisle_nr,
       l.module_nr,
       l.cardinal_nr,           -- ⭐ Numer kardynalny
       l.location_type,         -- ⭐ CARTON/PALLET
       i.volume_per_unit,
       i.weight_per_unit,
       s.shipment_type          -- B2C/B2B
   FROM shipment_items si
   LEFT JOIN wms_locations l ON si.location_code = l.location_code
   LEFT JOIN item_master i ON si.item_id = i.item_id
   LEFT JOIN shipments s ON si.shipment_id = s.shipment_id
   WHERE s.order_date >= SYSDATE - 7
       AND s.status IN ('NEW', 'READY_TO_PICK')
   ORDER BY s.shipment_id, l.cardinal_nr DESC;

4. Struktura tabel (DDL lub DESC):
   DESC WMS_SCHEMA.SHIPMENTS;
   DESC WMS_SCHEMA.SHIPMENT_ITEMS;
   DESC WMS_SCHEMA.WMS_LOCATIONS;
   DESC WMS_SCHEMA.STOCK;

PYTANIA TECHNICZNE:

1. Czy cardinal_nr jest w osobnej kolumnie w WMS_LOCATIONS?
2. Czy numeracja zawsze zaczyna się od 68?
3. Do którego modułu dokładnie sięgają lokalizacje:
   - Kartonowe? (15?)
   - Paletowe? (27?)
4. Czy w systemie są współrzędne X/Y czy musimy je wyliczyć?
5. Jaki jest dystans od stacji pakowania do wejścia w strefę wysokiego składu?

Dane mogą być zrzutami CSV z SQL Developer.

Dzięki!
Mateusz Łabęcki
```

**Wyślij email:** [ ]

---

### ✅ Zadanie 1.2: Stworzenie Plików Konfiguracyjnych

**Priorytet:** ⭐⭐⭐ WYSOKI
**Czas:** 30 min

#### Plik 1: `data/raw/warehouse_physical_layout.yaml`

```yaml
# Parametry Fizyczne Magazynu Liewood
# Data: 2025-10-13
# Źródło: Pomiary magazynu + specyfikacja techniczna

warehouse_layout:
  # Podstawowe wymiary
  num_aisles: 17

  # Lokalizacje paletowe (dochodzą do końca alejki)
  pallet_zone:
    modules_per_aisle: 27        # Moduły paletowe idą do końca alejki
    module_length_m: 2.8         # Długość jednego modułu
    max_cardinal_nr: 68          # Najwyższy numer kardynalny

  # Lokalizacje kartonowe (kończą się wcześniej!)
  carton_zone:
    modules_per_aisle: 15        # ⭐ Kartonowe kończą się wcześniej!
    module_length_m: 2.8         # Ta sama długość modułu
    end_before_pallet_m: 33.6    # O ile m wcześniej? (12 modułów × 2.8m)

  # Odstępy i offsety
  aisle_width_m: 3.35            # Szerokość między alejkami (środek-środek)
  front_offset_m: 1.6            # Offset z przodu alejki
  rear_offset_m: 1.6             # Offset z tyłu alejki

  # ⭐ KLUCZOWE - Dystans od pakowania do strefy
  packing_to_zone_entry_m: 15.0  # Dystans od stacji pakowania do wejścia w strefę wysokiego składu
  # TODO: Zmierzyć faktyczny dystans lub zapytać Arka!

  # Punkt startowy (stacja pakowania)
  entry_point:
    x: 0.0                       # Stacja pakowania na (0, 0)
    y: 0.0
    description: "Packing station - start/end point for pickers"

  # Metryka odległości
  distance_metric: "manhattan"   # L1 distance (Manhattan)
```

**Stwórz plik:** [ ]

---

#### Plik 2: `specifications/cardinal_to_module_mapping.md`

```markdown
# Mapowanie Numerów Kardynalnych na Moduły
# Data: 2025-10-13
# Magazyn: Liewood (LIE)

## Konwencja Numeracji

Picker idzie od stacji pakowania do końca alejki i z powrotem.
Numery kardynalne są przypisane od końca alejki do początku.

## Lokalizacje Paletowe (27 modułów)

| Cardinal Nr | Module Nr | Dystans od Wejścia (m) | Pozycja |
|-------------|-----------|------------------------|---------|
| 68          | 27        | 75.6                   | Koniec alejki (najdalej) |
| 67          | 26        | 72.8                   | |
| 66          | 25        | 70.0                   | |
| 65          | 24        | 67.2                   | |
| ...         | ...       | ...                    | |
| 44          | 3         | 8.4                    | |
| 43          | 2         | 5.6                    | |
| 42          | 1         | 2.8                    | Początek alejki (blisko wejścia) |

**Formuła:** `dystans = module_nr × 2.8m`

## Lokalizacje Kartonowe (15 modułów)

| Cardinal Nr | Module Nr | Dystans od Wejścia (m) | Pozycja |
|-------------|-----------|------------------------|---------|
| 68          | 15        | 42.0                   | ⭐ Koniec strefy kartonowej |
| 67          | 14        | 39.2                   | |
| 66          | 13        | 36.4                   | |
| 65          | 12        | 33.6                   | |
| ...         | ...       | ...                    | |
| 56          | 3         | 8.4                    | |
| 55          | 2         | 5.6                    | |
| 54          | 1         | 2.8                    | Początek alejki |

**Formuła:** `dystans = module_nr × 2.8m`

## ⚠️ UWAGA KRYTYCZNA

Lokalizacje kartonowe kończą się przy module 15, ale numery kardynalne
dalej rosną jakby szły do 27!

**Oznacza to:** Cardinal 68 dla kartonów ≠ Cardinal 68 dla palet!

- Cardinal 68 (CARTON) → Module 15 → 42.0m
- Cardinal 68 (PALLET) → Module 27 → 75.6m

**Dlatego:** Musimy ZAWSZE wiedzieć czy lokalizacja jest CARTON czy PALLET!

## Całkowita Odległość od Stacji Pakowania

```
Odległość Total = Packing→Zone + Module Position

Gdzie:
- Packing→Zone = 15.0m (do zmierzenia!)
- Module Position = module_nr × 2.8m

Przykłady:
- Cardinal 68 (PALLET, Module 27): 15.0 + 75.6 = 90.6m
- Cardinal 68 (CARTON, Module 15): 15.0 + 42.0 = 57.0m
- Cardinal 42 (PALLET, Module 1):  15.0 + 2.8  = 17.8m
```

## Do Walidacji z Arkadiuszem

- [ ] Czy cardinal 68 jest najwyższy numer?
- [ ] Czy to jest stała dla wszystkich alejek?
- [ ] Czy kartonowe faktycznie kończą się na module 15?
- [ ] Jaki jest faktyczny dystans Packing→Zone?
```

**Stwórz plik:** [ ]

---

#### Plik 3: `specifications/warehouse_layout_diagram.txt`

```
┌────────────────────────────────────────────────────────────────────────────┐
│                    MAGAZYN LIEWOOD - UKŁAD ALEJKI                          │
│                         WIDOK Z GÓRY (TOP VIEW)                            │
└────────────────────────────────────────────────────────────────────────────┘

        🚶 STACJA PAKOWANIA (PACKING STATION)
        ↓  Entry/Exit Point: (0, 0)
        ↓
        ↓ ~15m (dystans do strefy - DO ZMIERZENIA!)
        ↓
    ╔═══════════════════════════════════════════════╗
    ║   WEJŚCIE DO STREFY WYSOKIEGO SKŁADU         ║
    ╚═══════════════════════════════════════════════╝
        ↓
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ ALEJKA 12 (przykład)                                                     ┃
┃                                                                           ┃
┃ MODUŁY:    1    2    3    4  ...  14   15 │ 16   17  ...  26   27       ┃
┃            ├────┼────┼────┼───────┼────┼───┼────┼────┼─────┼────┼──      ┃
┃            │2.8m│    │    │       │    │   │    │    │     │    │        ┃
┃            │    │    │    │       │    │   │    │    │     │    │        ┃
┃ KARTON:    ████████████████████████████████│    │    │     │    │        ┃
┃ (poziomy   │ Lokalizacje kartonowe         │    │    │     │    │        ┃
┃  A-E)      │ Cardinal: 54 → 55 → ... → 68  │    │    │     │    │        ┃
┃            │                               │    │    │     │    │        ┃
┃            │ ◄────── 15 modułów ──────────►│    │    │     │    │        ┃
┃            │ (42.0 metrów)                 │    │    │     │    │        ┃
┃            │                               │    │    │     │    │        ┃
┃            │ ⚠️  KOŃCZY SIĘ TUTAJ!          │    │    │     │    │        ┃
┃            │                               │    │    │     │    │        ┃
┃ PALLET:    │                               ██████████████████████████████ ┃
┃ (poziomy   │                               │ Lokalizacje paletowe       │┃
┃  A-E)      │                               │ Cardinal: 42 → 43 → ... →68││
┃            │                               │                            ││
┃            │                               │ ◄──── 27 modułów ─────────►││
┃            │                               │ (75.6 metrów)              ││
┃            │                               │                            ││
┃            └───────────────────────────────┴────────────────────────────┘┃
┃                                                                           ┃
┃ Cardinal numbers: 68 ← 67 ← 66 ← 65 ... ← 44 ← 43 ← 42                  ┃
┃                  (od końca alejki do początku)                           ┃
┃                                                                           ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

┌────────────────────────────────────────────────────────────────────────────┐
│                              WYMIARY                                       │
├────────────────────────────────────────────────────────────────────────────┤
│ Długość modułu:                2.8 m                                       │
│ Szerokość alejki (środek):     3.35 m                                      │
│ Liczba alejek:                 17                                          │
│                                                                            │
│ STREFA KARTONOWA:                                                          │
│   - Moduły: 1-15                                                           │
│   - Długość: 15 × 2.8m = 42.0m                                            │
│   - Cardinal: 54-68                                                        │
│                                                                            │
│ STREFA PALETOWA:                                                           │
│   - Moduły: 1-27                                                           │
│   - Długość: 27 × 2.8m = 75.6m                                            │
│   - Cardinal: 42-68                                                        │
│                                                                            │
│ DYSTANS OD PAKOWANIA DO STREFY:                                            │
│   - ~15.0m (DO ZMIERZENIA!)                                               │
└────────────────────────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────────────────────────┐
│                         PRZYKŁAD TRASY PICKERA                             │
├────────────────────────────────────────────────────────────────────────────┤
│                                                                            │
│ Zlecenie: Pick z lokalizacji 12-05-A (CARTON, Cardinal 58)                │
│                                                                            │
│ Trasa:                                                                     │
│   1. Start: Stacja pakowania (0, 0)         → 0m                          │
│   2. Do wejścia strefy                       → 15m                         │
│   3. Do alejki 12, module 5 (5 × 2.8)       → 14m                         │
│   4. Powrót do pakowania (15 + 14)           → 29m                         │
│                                                                            │
│ TOTAL: 0 + 15 + 14 + 29 = 58m                                             │
│                                                                            │
└────────────────────────────────────────────────────────────────────────────┘

LEGENDA:
████ - Strefa aktywna (lokalizacje)
│    - Granica modułu
◄──► - Zakres strefy
🚶   - Picker
⚠️   - Uwaga krytyczna
```

**Stwórz plik:** [ ]

---

## 📋 FAZA 2: PRZED OBIADEM (1-2h) - Analiza Otrzymanych Danych

### ✅ Zadanie 2.1: Weryfikacja Danych od Arkadiusza

**Priorytet:** ⭐⭐⭐ WYSOKI
**Czas:** 30 min

**Sprawdź czy otrzymałeś:**
- [ ] `locations_master.csv` - z cardinal_nr i location_type
- [ ] `location_classes.csv` - z max_module_nr
- [ ] `shipment_items_sample.csv` - z lokalizacjami
- [ ] DDL/DESC tabel
- [ ] Odpowiedzi na pytania techniczne

**Jeśli NIE otrzymałeś do 12:00 → zadzwoń do Arka!**

---

### ✅ Zadanie 2.2: Eksploracyjna Analiza Danych

**Priorytet:** ⭐⭐⭐ WYSOKI
**Czas:** 1h

```bash
# Przejdź do folderu projektu
cd /home/mateusz-labecki/programowanie/picker_optimization/liewood_wave_optimizer

# Aktywuj środowisko
conda activate picker_optimization

# Uruchom Jupyter lub IPython
jupyter notebook
# LUB
ipython
```

**Analiza w Jupyter/IPython:**

```python
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# 1. Załaduj dane lokalizacji
locations = pd.read_csv('data/raw/locations_master.csv')

print("=" * 80)
print("LOCATIONS DATA")
print("=" * 80)
print(f"Total locations: {len(locations)}")
print(f"\nColumns: {locations.columns.tolist()}")
print(f"\nFirst 10 rows:")
print(locations.head(10))

# 2. Sprawdź typy lokalizacji
print("\n" + "=" * 80)
print("LOCATION TYPES")
print("=" * 80)
print(locations['location_type'].value_counts())

# 3. Sprawdź numery kardynalne
print("\n" + "=" * 80)
print("CARDINAL NUMBERS")
print("=" * 80)
print(f"Min cardinal: {locations['cardinal_nr'].min()}")
print(f"Max cardinal: {locations['cardinal_nr'].max()}")
print(f"Unique cardinals: {locations['cardinal_nr'].nunique()}")

# 4. Analiza per typ lokalizacji
print("\n" + "=" * 80)
print("MODULES PER LOCATION TYPE")
print("=" * 80)
for loc_type in locations['location_type'].unique():
    subset = locations[locations['location_type'] == loc_type]
    print(f"\n{loc_type}:")
    print(f"  Max module: {subset['module_nr'].max()}")
    print(f"  Min module: {subset['module_nr'].min()}")
    print(f"  Cardinal range: {subset['cardinal_nr'].min()}-{subset['cardinal_nr'].max()}")

# 5. Sprawdź braki danych
print("\n" + "=" * 80)
print("MISSING VALUES")
print("=" * 80)
print(locations.isnull().sum())

# 6. Przykładowe lokalizacje każdego typu
print("\n" + "=" * 80)
print("SAMPLE LOCATIONS PER TYPE")
print("=" * 80)
for loc_type in locations['location_type'].unique():
    print(f"\n{loc_type} (first 5):")
    subset = locations[locations['location_type'] == loc_type].head()
    print(subset[['location_code', 'aisle_nr', 'module_nr', 'cardinal_nr']])

# 7. Załaduj klasy lokalizacji
classes = pd.read_csv('data/raw/location_classes.csv')
print("\n" + "=" * 80)
print("LOCATION CLASSES")
print("=" * 80)
print(classes)

# 8. Zapisz notatki
notes = f"""
# Data Analysis Notes - {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M')}

## Locations Summary
- Total locations: {len(locations)}
- Location types: {locations['location_type'].unique().tolist()}
- Cardinal range: {locations['cardinal_nr'].min()}-{locations['cardinal_nr'].max()}
- Aisles: {locations['aisle_nr'].min()}-{locations['aisle_nr'].max()}

## Location Types Details
"""

for loc_type in locations['location_type'].unique():
    subset = locations[locations['location_type'] == loc_type]
    notes += f"""
### {loc_type}
- Count: {len(subset)}
- Module range: {subset['module_nr'].min()}-{subset['module_nr'].max()}
- Cardinal range: {subset['cardinal_nr'].min()}-{subset['cardinal_nr'].max()}
"""

notes += "\n## Issues Found\n"
notes += "- TODO: List any data quality issues\n"

# Zapisz notatki
with open('data/output/data_analysis_notes.txt', 'w') as f:
    f.write(notes)

print("\n✅ Notes saved to data/output/data_analysis_notes.txt")
```

**Zapisz notatki:** [ ]

---

## 📋 FAZA 3: PO OBIEDZIE (2-3h) - Implementacja Location Converter

### ✅ Zadanie 3.1: Implementacja LocationConverter

**Priorytet:** ⭐⭐⭐ WYSOKI
**Czas:** 2h

**Plik:** `data/converters.py`

```python
"""Location coordinate conversion.

Converts WMS location codes to warehouse coordinates for distance calculations.
Supports both CARTON and PALLET location types with different zone lengths.
"""

from typing import Tuple, Dict, Optional
import re
import yaml
from pathlib import Path

class LocationConverter:
    """Convert WMS locations to (x, y) coordinates.

    Handles:
    - CARTON zones (shorter, modules 1-15)
    - PALLET zones (full length, modules 1-27)
    - Distance from packing station to zone entry
    - Cardinal number to module mapping
    """

    def __init__(self, config_file: Optional[Path] = None):
        """Initialize converter with warehouse configuration.

        Args:
            config_file: Path to warehouse_physical_layout.yaml
        """
        if config_file is None:
            config_file = Path(__file__).parent / "raw" / "warehouse_physical_layout.yaml"

        with open(config_file, 'r') as f:
            self.config = yaml.safe_load(f)['warehouse_layout']

        # Extract key parameters
        self.packing_to_zone_m = self.config['packing_to_zone_entry_m']
        self.module_length_m = self.config['pallet_zone']['module_length_m']
        self.aisle_width_m = self.config['aisle_width_m']

        # Max modules per zone type
        self.carton_max_module = self.config['carton_zone']['modules_per_aisle']
        self.pallet_max_module = self.config['pallet_zone']['modules_per_aisle']
        self.max_cardinal = self.config['pallet_zone']['max_cardinal_nr']

    def parse_location(self, location_code: str) -> Dict[str, any]:
        """Parse WMS location code into components.

        Example formats (TO BE CONFIRMED WITH ARKADIUSZ):
        - "12-03-A" → aisle=12, module=3, level=A
        - "A12-03-B" → aisle=12, module=3, level=B

        Args:
            location_code: WMS location string

        Returns:
            Dictionary with aisle, module, level components

        Raises:
            ValueError: If location code format is invalid
        """
        # TODO: Update regex based on actual WMS format from Arkadiusz
        # Current assumption: "12-03-A" format

        pattern = r'(\d+)-(\d+)-([A-Z])'
        match = re.match(pattern, location_code)

        if not match:
            raise ValueError(f"Invalid location code format: {location_code}")

        aisle = int(match.group(1))
        module = int(match.group(2))
        level = match.group(3)

        return {
            'aisle': aisle,
            'module': module,
            'level': level
        }

    def location_to_coordinates(
        self,
        location_code: str,
        location_type: str,
        aisle_nr: int,
        module_nr: int
    ) -> Tuple[float, float]:
        """Convert location to (x, y) coordinates.

        X-axis: Along the aisle (depth)
        Y-axis: Across aisles (width)

        Args:
            location_code: WMS location code
            location_type: "CARTON" or "PALLET"
            aisle_nr: Aisle number (1-17)
            module_nr: Module number (1-15 for carton, 1-27 for pallet)

        Returns:
            (x, y) coordinates in meters from packing station

        Raises:
            ValueError: If module exceeds max for location type
        """
        # Validate module number
        if location_type.upper() == "CARTON" and module_nr > self.carton_max_module:
            raise ValueError(
                f"Module {module_nr} exceeds max for CARTON ({self.carton_max_module})"
            )
        elif location_type.upper() == "PALLET" and module_nr > self.pallet_max_module:
            raise ValueError(
                f"Module {module_nr} exceeds max for PALLET ({self.pallet_max_module})"
            )

        # X: Distance along aisle
        # = distance from packing to zone entry + position in module
        x = self.packing_to_zone_m + (module_nr * self.module_length_m)

        # Y: Distance across aisles
        y = aisle_nr * self.aisle_width_m

        return (x, y)

    def cardinal_to_module(
        self,
        cardinal_nr: int,
        location_type: str
    ) -> int:
        """Convert cardinal number to module number.

        Cardinal numbers go from high (far from entry) to low (near entry).

        For PALLET:  68 (module 27) → 67 (26) → ... → 42 (1)
        For CARTON:  68 (module 15) → 67 (14) → ... → 54 (1)

        Args:
            cardinal_nr: Cardinal number from WMS
            location_type: "CARTON" or "PALLET"

        Returns:
            Module number
        """
        if location_type.upper() == "CARTON":
            max_module = self.carton_max_module
            min_cardinal = self.max_cardinal - max_module + 1
            module = cardinal_nr - min_cardinal + 1
        else:  # PALLET
            max_module = self.pallet_max_module
            min_cardinal = self.max_cardinal - max_module + 1
            module = cardinal_nr - min_cardinal + 1

        return module

    def cardinal_to_distance(
        self,
        cardinal_nr: int,
        location_type: str
    ) -> float:
        """Calculate distance from packing station based on cardinal number.

        Args:
            cardinal_nr: Cardinal number from WMS
            location_type: "CARTON" or "PALLET"

        Returns:
            Distance in meters from packing station
        """
        module = self.cardinal_to_module(cardinal_nr, location_type)
        distance = self.packing_to_zone_m + (module * self.module_length_m)
        return distance


# Unit tests
def test_converter():
    """Test location converter with sample data."""
    converter = LocationConverter()

    # Test 1: PALLET location
    x, y = converter.location_to_coordinates(
        "12-27-A", "PALLET", aisle_nr=12, module_nr=27
    )
    print(f"Test 1 - PALLET (aisle 12, module 27): ({x:.2f}, {y:.2f})")
    assert x == 15.0 + 27 * 2.8, "X coordinate incorrect"
    assert y == 12 * 3.35, "Y coordinate incorrect"

    # Test 2: CARTON location
    x, y = converter.location_to_coordinates(
        "12-15-A", "CARTON", aisle_nr=12, module_nr=15
    )
    print(f"Test 2 - CARTON (aisle 12, module 15): ({x:.2f}, {y:.2f})")
    assert x == 15.0 + 15 * 2.8, "X coordinate incorrect"

    # Test 3: Cardinal to module (PALLET)
    module = converter.cardinal_to_module(68, "PALLET")
    print(f"Test 3 - Cardinal 68 (PALLET) → Module {module}")
    assert module == 27, "Module should be 27 for cardinal 68 PALLET"

    # Test 4: Cardinal to module (CARTON)
    module = converter.cardinal_to_module(68, "CARTON")
    print(f"Test 4 - Cardinal 68 (CARTON) → Module {module}")
    assert module == 15, "Module should be 15 for cardinal 68 CARTON"

    # Test 5: Cardinal to distance
    distance = converter.cardinal_to_distance(68, "PALLET")
    print(f"Test 5 - Cardinal 68 (PALLET) distance: {distance:.2f}m")

    distance = converter.cardinal_to_distance(68, "CARTON")
    print(f"Test 6 - Cardinal 68 (CARTON) distance: {distance:.2f}m")

    print("\n✅ All tests passed!")


if __name__ == "__main__":
    test_converter()
```

**Implementuj:** [ ]
**Uruchom testy:** [ ]

---

## 📋 FAZA 4: KONIEC DNIA (1h) - Dokumentacja i Commit

### ✅ Zadanie 4.1: Update README Development Status

**Priorytet:** ⭐⭐ ŚREDNI
**Czas:** 15 min

```markdown
### 🚧 In Progress (Sprint 1 - Data Analysis)
- ✅ Data structure analysis completed
- ✅ Location converter implemented (CARTON/PALLET zones)
- ✅ Distance calculations from packing station
- ✅ Cardinal number to module mapping
- 🔄 FileDataLoader implementation (in progress)
- ⏳ Data validation (pending data from Arkadiusz)
```

**Update README:** [ ]

---

### ✅ Zadanie 4.2: Git Commit

**Priorytet:** ⭐⭐ ŚREDNI
**Czas:** 10 min

```bash
cd /home/mateusz-labecki/programowanie/picker_optimization/liewood_wave_optimizer

# Sprawdź co zmieniłeś
git status

# Dodaj nowe pliki
git add data/converters.py
git add data/raw/warehouse_physical_layout.yaml
git add specifications/cardinal_to_module_mapping.md
git add specifications/warehouse_layout_diagram.txt
git add specifications/plan_pracy_2025-10-13.md

# Commit
git commit -m "Sprint 1: Location converter with CARTON/PALLET zones

- Implemented LocationConverter with dual zone support
- Added warehouse physical layout configuration
- Documented cardinal number mapping
- Created warehouse layout diagram
- Distance calculations from packing station

Ready for data loading once CSV files arrive from Arkadiusz.
"

# Push (jeśli masz remote repo)
# git push origin main
```

**Commit changes:** [ ]

---

### ✅ Zadanie 4.3: Notatki na Następny Dzień

**Priorytet:** ⭐ NISKI
**Czas:** 10 min

Stwórz plik: `specifications/notatki_2025-10-13.md`

```markdown
# Notatki - 13 Października 2025

## Co Zrobiono Dzisiaj

- [ ] Email do Arka wysłany
- [ ] Pliki konfiguracyjne stworzone
- [ ] LocationConverter zaimplementowany
- [ ] Testy jednostkowe napisane i przeszły
- [ ] Analiza danych (jeśli otrzymane od Arka)
- [ ] README zaktualizowany
- [ ] Commit do Git

## Otrzymane Dane

- [ ] locations_master.csv: TAK/NIE
- [ ] location_classes.csv: TAK/NIE
- [ ] shipment_items_sample.csv: TAK/NIE
- [ ] DDL/DESC tabel: TAK/NIE

## Odpowiedzi od Arkadiusza

1. Format location_code: _________________
2. Cardinal_nr w osobnej kolumnie: TAK/NIE
3. Max cardinal: _________________
4. Kartonowe do modułu: _________________
5. Paletowe do modułu: _________________
6. Dystans pakowanie→strefa: _________________

## Problemy Napotkane

1. ___________________________________
2. ___________________________________
3. ___________________________________

## Zadania na Jutro (14.10.2025)

1. Jeśli otrzymano dane → walidacja konwersji
2. FileDataLoader implementation
3. Distance matrix creation
4. Visualization - warehouse map
5. Integration with Streamlit UI

## Pytania do Rozwiązania

1. ___________________________________
2. ___________________________________
```

**Wypełnij notatki:** [ ]

---

## 📊 Podsumowanie Dnia

### Oczekiwane Rezultaty

**Do końca dnia powinieneś mieć:**

✅ **Kod:**
- LocationConverter zaimplementowany i przetestowany
- Pliki konfiguracyjne (YAML, MD)
- Testy jednostkowe działają

✅ **Dane (od Arkadiusza):**
- locations_master.csv
- location_classes.csv
- shipment_items_sample.csv
- DDL/DESC tabel

✅ **Dokumentacja:**
- README zaktualizowany
- Notatki z analizy danych
- Git commit wykonany

✅ **Wiedza:**
- Dokładny format lokalizacji WMS
- Parametry fizyczne magazynu
- Struktura danych Oracle

---

## ⚠️ Blokery / Ryzyka

1. **Brak danych od Arkadiusza do 12:00** → Zadzwoń lub napisz przypomnienie
2. **Format lokalizacji inny niż zakładano** → Dostosuj regex w parse_location()
3. **Dystans pakowanie→strefa nieznany** → Zmierz lub oszacuj z operacją

---

## 💡 Tips

1. **Zapisuj wszystko** - każdy fragment kodu, każdą analizę
2. **Commituj często** - po każdym działającym feature
3. **Pytaj Arka** - lepiej zapytać 10x niż założyć źle
4. **Testuj na małych danych** - 10-20 lokalizacji wystarczy
5. **Dokumentuj założenia** - zapisz co założyłeś gdy brakło danych

---

**Koniec Planu Pracy na 13.10.2025**

**Następny plan:** `plan_pracy_2025-10-14.md` (zostanie stworzony jutro wieczorem)
