# Instrukcja instalacji środowiska Conda - Optymalizacja Pickerów

## 1. Instalacja Conda na Ubuntu

### Opcja A: Miniconda (zalecana - lekka)
```bash
# Pobierz installer
wget https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh

# Uruchom instalację
bash Miniconda3-latest-Linux-x86_64.sh

# Podczas instalacji:
# - Przeczytaj licencję (Enter kilka razy)
# - Potwierdź lokalizację: /home/user/miniconda3 (Enter)
# - WAŻNE: Na pytanie "Do you wish the installer to initialize Miniconda3" - odpowiedz YES

# Restart terminala lub:
source ~/.bashrc

# Sprawdź instalację
conda --version
```

### Opcja B: Miniforge z Mamba (szybsza alternatywa)
```bash
# Pobierz Miniforge
curl -L -O "https://github.com/conda-forge/miniforge/releases/latest/download/Miniforge3-$(uname)-$(uname -m).sh"

# Instalacja
bash Miniforge3-$(uname)-$(uname -m).sh

# Restart terminala
source ~/.bashrc

# Sprawdź
mamba --version
conda --version
```

## 2. Instalacja narzędzi systemowych Ubuntu

```bash
# Wyłącz conda tymczasowo
conda deactivate

# Zainstaluj narzędzia kompilacji (potrzebne dla niektórych pakietów Python)
sudo apt update
sudo apt install build-essential python3-dev

# Sprawdź instalację
gcc --version
```

## 3. Tworzenie środowiska projektowego

```bash
# Wróć do conda
conda activate base

# Stwórz środowisko z Python 3.12
conda create -n picker_optimization python=3.12

# Aktywuj środowisko
conda activate picker_optimization
```

## 4. Instalacja pakietów

### Pakiety przez conda (zalecane - z optymalizacjami)
```bash
# Core data science stack
conda install pandas numpy scipy matplotlib seaborn jupyter

# Machine learning
conda install scikit-learn

# Narzędzia kompilacji
conda install cython
```

### Pakiety specjalistyczne przez pip
```bash
# Optymalizacja tras
pip install ortools

# Zaawansowany clustering
pip install hdbscan

# Grafy i sieci
pip install networkx

# Wizualizacje interaktywne
pip install plotly dash

# Web aplikacje
pip install streamlit

# SQL integration
pip install sqlalchemy psycopg2-binary pymysql

# Jupyter widgets
pip install ipywidgets

# Dodatkowe narzędzia
pip install tqdm
```

## 5. Test instalacji

```python
# Uruchom w środowisku picker_optimization
python

# Test importów
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.graph_objects as go
import sklearn
import hdbscan
from ortools.constraint_solver import pywrapcp
import networkx as nx
import sqlalchemy as sa
import streamlit as st

print("✅ Wszystkie biblioteki zainstalowane poprawnie!")
```

## 6. Eksport środowiska (backup)

```bash
# Kompletny eksport conda
conda env export > picker_optimization.yml

# Lista pakietów pip
pip freeze > requirements.txt

# Lista wszystkich pakietów conda
conda list > conda_packages.txt
```

## 7. Odtworzenie środowiska (na nowej maszynie)

### Z pliku conda
```bash
# Stwórz środowisko z eksportu
conda env create -f picker_optimization.yml

# Aktywuj
conda activate picker_optimization
```

### Ręczne odtworzenie
```bash
# Stwórz środowisko
conda create -n picker_optimization python=3.12
conda activate picker_optimization

# Zainstaluj z requirements.txt
pip install -r requirements.txt

# Lub zainstaluj pakiety conda osobno
conda install pandas numpy scipy matplotlib seaborn jupyter scikit-learn cython
```

## 8. Zarządzanie środowiskami

```bash
# Lista środowisk
conda env list

# Aktywacja/deaktywacja
conda activate picker_optimization
conda deactivate

# Usunięcie środowiska
conda env remove -n picker_optimization

# Aktualizacja conda
conda update conda

# Aktualizacja wszystkich pakietów w środowisku
conda update --all
```

## 9. Struktura projektu

```
picker_optimization/
├── app/                           # Interfejs NiceGUI + FastAPI
│   ├── main.py                    # Punkt wejściowy aplikacji
│   ├── services/                  # Logika biznesowa UI
│   └── ui/                        # Komponenty i strony NiceGUI
├── src/
│   └── liewood_wave_optimizer/    # Core algorytmiczny (zainstalowany jako pakiet)
│       ├── optimization/          # Macierz odległości, VRP, Monotonic
│       └── wave_planning/         # Logika planowania fal
├── config/                        # Pliki konfiguracyjne YAML/JSON
├── data/                          # Dane testowe i przetworzone
├── scripts/                       # Skrypty pomocnicze i AI ingestion
├── tests/                         # Testy jednostkowe i integracyjne
└── run.sh                         # Główny skrypt uruchamiający
```

## 10. Uruchomienie aplikacji

```bash
# Aktywuj środowisko
conda activate picker_optimization

# 1. Uruchomienie przez skrypt pomocniczy (zalecane)
./run.sh --reload

# 2. Uruchomienie bezpośrednie (Python)
python app/main.py

# 3. Uruchomienie przez Uvicorn (produkcyjne)
python -m uvicorn app.main:fastapi_app --host 0.0.0.0 --port 8080
```

## Rozwiązywanie problemów

### Problem z NiceGUI / FastAPI
```bash
# Upewnij się, że port 8080 nie jest zajęty
fuser -k 8080/tcp

# Sprawdź logi w konsoli - NiceGUI raportuje błędy UI tam
```

### Problem z conda PATH
```bash
# Ręczne dodanie do PATH
export PATH="$HOME/miniconda3/bin:$PATH"

# Lub reinicjalizacja
~/miniconda3/bin/conda init bash
source ~/.bashrc
```

---

**Uwaga:** To środowisko jest zoptymalizowane pod projekty optymalizacji tras, machine learning i analizę danych przestrzennych w magazynach.
