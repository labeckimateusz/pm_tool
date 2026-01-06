# Checklist - 13 Października 2025
# Picker Optimization Project - Sprint 1: Data Analysis

**Projekt:** Liewood Wave Optimizer
**GLPI:** 20749
**Data:** 2025-10-13 (Poniedziałek)

---

## 🎯 Cel Dnia

Zebrać i przeanalizować dane z WMS, zaimplementować konwersję lokalizacji z uwzględnieniem stref kartonowych i paletowych, oraz dystansu od stacji pakowania.

---

## 📋 FAZA 1: PORANEK (2-3h) - Zbieranie Danych

### ✅ Zadanie 1.1: Email do Arkadiusza Sobczyka
**Priorytet:** ⭐⭐⭐ WYSOKI | **Czas:** 15 min

- [ ] Wyślij email do Arkadiusza z prośbą o dane
- [ ] Dołącz zapytania SQL (locations_master.csv)
- [ ] Dołącz zapytania SQL (location_classes.csv)
- [ ] Dołącz zapytania SQL (shipment_items_sample.csv)
- [ ] Dołącz prośbę o DDL/DESC tabel
- [ ] Wyślij pytania techniczne (5 pytań o cardinal_nr, moduły, dystanse)

---

### ✅ Zadanie 1.2: Stworzenie Plików Konfiguracyjnych
**Priorytet:** ⭐⭐⭐ WYSOKI | **Czas:** 30 min

#### Plik 1: warehouse_physical_layout.yaml
- [ ] Stwórz plik `data/raw/warehouse_physical_layout.yaml`
- [ ] Dodaj sekcję warehouse_layout
- [ ] Dodaj parametry pallet_zone (27 modułów)
- [ ] Dodaj parametry carton_zone (15 modułów)
- [ ] Dodaj packing_to_zone_entry_m (15.0m - DO ZMIERZENIA!)
- [ ] Dodaj aisle_width_m (3.35m)
- [ ] Dodaj module_length_m (2.8m)

#### Plik 2: cardinal_to_module_mapping.md
- [ ] Stwórz plik `specifications/cardinal_to_module_mapping.md`
- [ ] Dodaj tabelę mapowania dla lokalizacji paletowych (42-68)
- [ ] Dodaj tabelę mapowania dla lokalizacji kartonowych (54-68)
- [ ] Dodaj sekcję "UWAGA KRYTYCZNA" o różnicy CARTON vs PALLET
- [ ] Dodaj formuły dystansu
- [ ] Dodaj sekcję walidacji (4 pytania)

#### Plik 3: warehouse_layout_diagram.txt
- [ ] Stwórz plik `specifications/warehouse_layout_diagram.txt`
- [ ] Dodaj diagram ASCII magazynu
- [ ] Oznacz strefy kartonowe (moduły 1-15)
- [ ] Oznacz strefy paletowe (moduły 1-27)
- [ ] Dodaj wymiary i legendę
- [ ] Dodaj przykład trasy pickera

---

## 📋 FAZA 2: PRZED OBIADEM (1-2h) - Analiza Danych

### ✅ Zadanie 2.1: Weryfikacja Danych od Arkadiusza
**Priorytet:** ⭐⭐⭐ WYSOKI | **Czas:** 30 min

**Sprawdź czy otrzymałeś:**
- [ ] locations_master.csv (z cardinal_nr i location_type)
- [ ] location_classes.csv (z max_module_nr)
- [ ] shipment_items_sample.csv (z lokalizacjami)
- [ ] DDL/DESC tabel Oracle
- [ ] Odpowiedzi na pytania techniczne

**Jeśli NIE otrzymano do 12:00:**
- [ ] Zadzwoń do Arkadiusza
- [ ] Lub napisz przypomnienie email/Teams

---

### ✅ Zadanie 2.2: Eksploracyjna Analiza Danych
**Priorytet:** ⭐⭐⭐ WYSOKI | **Czas:** 1h

**Setup:**
- [ ] Aktywuj środowisko: `conda activate picker_optimization`
- [ ] Uruchom Jupyter Notebook lub IPython
- [ ] Przejdź do folderu projektu

**Analiza w Jupyter:**
- [ ] Załaduj locations_master.csv
- [ ] Sprawdź liczebność lokalizacji
- [ ] Sprawdź typy lokalizacji (value_counts)
- [ ] Sprawdź numery kardynalne (min, max, unique)
- [ ] Analiza per typ lokalizacji (module_nr ranges)
- [ ] Sprawdź braki danych (isnull().sum())
- [ ] Wyświetl przykładowe lokalizacje każdego typu
- [ ] Załaduj location_classes.csv
- [ ] Zapisz notatki do `data/output/data_analysis_notes.txt`

---

## 📋 FAZA 3: PO OBIEDZIE (2-3h) - Implementacja Location Converter

### ✅ Zadanie 3.1: Implementacja LocationConverter
**Priorytet:** ⭐⭐⭐ WYSOKI | **Czas:** 2h

**Plik: data/converters.py**

- [ ] Stwórz klasę LocationConverter
- [ ] Dodaj __init__ z ładowaniem YAML config
- [ ] Dodaj parametry: packing_to_zone_m, module_length_m, aisle_width_m
- [ ] Dodaj parametry: carton_max_module (15), pallet_max_module (27)
- [ ] Implementuj parse_location() - regex parsing location_code
- [ ] Implementuj location_to_coordinates() - (x, y) conversion
- [ ] Implementuj cardinal_to_module() - CARTON vs PALLET
- [ ] Implementuj cardinal_to_distance() - dystans od pakowania
- [ ] Dodaj docstringi do wszystkich metod
- [ ] Dodaj type hints (Tuple, Dict, Optional)

**Testy jednostkowe:**
- [ ] Test 1: PALLET location (aisle 12, module 27)
- [ ] Test 2: CARTON location (aisle 12, module 15)
- [ ] Test 3: Cardinal to module (PALLET, cardinal 68 → module 27)
- [ ] Test 4: Cardinal to module (CARTON, cardinal 68 → module 15)
- [ ] Test 5: Cardinal to distance (PALLET, cardinal 68)
- [ ] Test 6: Cardinal to distance (CARTON, cardinal 68)
- [ ] Uruchom testy: `python data/converters.py`
- [ ] Wszystkie testy przeszły ✅

---

## 📋 FAZA 4: KONIEC DNIA (1h) - Dokumentacja i Commit

### ✅ Zadanie 4.1: Update README Development Status
**Priorytet:** ⭐⭐ ŚREDNI | **Czas:** 15 min

**Zaktualizuj sekcję "Development Status" w README.md:**
- [ ] Oznacz jako ✅ "Data structure analysis"
- [ ] Oznacz jako ✅ "Location converter implemented"
- [ ] Oznacz jako ✅ "Distance calculations from packing station"
- [ ] Oznacz jako ✅ "Cardinal number to module mapping"
- [ ] Dodaj 🔄 "FileDataLoader implementation (in progress)"
- [ ] Dodaj ⏳ "Data validation (pending data from Arkadiusz)"

---

### ✅ Zadanie 4.2: Git Commit
**Priorytet:** ⭐⭐ ŚREDNI | **Czas:** 10 min

- [ ] `cd /home/mateusz-labecki/programowanie/picker_optimization/liewood_wave_optimizer`
- [ ] `git status` - sprawdź zmiany
- [ ] `git add data/converters.py`
- [ ] `git add data/raw/warehouse_physical_layout.yaml`
- [ ] `git add specifications/cardinal_to_module_mapping.md`
- [ ] `git add specifications/warehouse_layout_diagram.txt`
- [ ] `git add specifications/plan_pracy_2025-10-13.md`
- [ ] Git commit z opisem (Sprint 1: Location converter)
- [ ] (Opcjonalnie) `git push origin main`

---

### ✅ Zadanie 4.3: Notatki na Następny Dzień
**Priorytet:** ⭐ NISKI | **Czas:** 10 min

- [ ] Stwórz plik `specifications/notatki_2025-10-13.md`
- [ ] Wypełnij sekcję "Co Zrobiono Dzisiaj" (checklisty)
- [ ] Wypełnij sekcję "Otrzymane Dane" (TAK/NIE)
- [ ] Wypełnij sekcję "Odpowiedzi od Arkadiusza" (parametry)
- [ ] Wypełnij sekcję "Problemy Napotkane"
- [ ] Wypełnij sekcję "Zadania na Jutro"
- [ ] Zapisz notatki

---

## 📊 Podsumowanie - Oczekiwane Rezultaty

### ✅ Kod
- [ ] LocationConverter zaimplementowany
- [ ] Testy jednostkowe działają
- [ ] Pliki konfiguracyjne stworzone (3 pliki)

### ✅ Dane (od Arkadiusza)
- [ ] locations_master.csv otrzymany
- [ ] location_classes.csv otrzymany
- [ ] shipment_items_sample.csv otrzymany
- [ ] DDL/DESC tabel otrzymany

### ✅ Dokumentacja
- [ ] README zaktualizowany
- [ ] Notatki z analizy danych zapisane
- [ ] Git commit wykonany
- [ ] Notatki na następny dzień wypełnione

### ✅ Wiedza
- [ ] Znasz dokładny format lokalizacji WMS
- [ ] Znasz parametry fizyczne magazynu
- [ ] Znasz strukturę danych Oracle
- [ ] Wiesz jak działa numeracja kardynalna

---

## ⚠️ Blokery / Ryzyka

- [ ] **BLOKER**: Brak danych od Arkadiusza do 12:00
  - **Akcja**: Zadzwoń lub napisz przypomnienie

- [ ] **RYZYKO**: Format lokalizacji inny niż zakładano
  - **Akcja**: Dostosuj regex w parse_location()

- [ ] **RYZYKO**: Dystans pakowanie→strefa nieznany
  - **Akcja**: Zmierz lub oszacuj z operacją

---

## 💡 Przypomnienia

1. ✅ Zapisuj wszystko - każdy fragment kodu, każdą analizę
2. ✅ Commituj często - po każdym działającym feature
3. ✅ Pytaj Arka - lepiej zapytać 10x niż założyć źle
4. ✅ Testuj na małych danych - 10-20 lokalizacji wystarczy
5. ✅ Dokumentuj założenia - zapisz co założyłeś gdy brakło danych

---

## 📅 Następne Kroki

**Jutro (14.10.2025):**
1. Jeśli otrzymano dane → walidacja konwersji
2. FileDataLoader implementation
3. Distance matrix creation
4. Visualization - warehouse map
5. Integration with Streamlit UI

---

**Koniec Checklisty na 13.10.2025**

**Status planu:** `specifications/plan_pracy_2025-10-13.md`
**Następny plan:** `plan_pracy_2025-10-14.md` (zostanie stworzony jutro wieczorem)
