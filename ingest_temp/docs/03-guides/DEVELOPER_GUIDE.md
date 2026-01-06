# Developer Guide - Liewood Wave Optimizer

**Last Updated:** 2025-12-31

This guide provides all the necessary information for developers to set up the project, understand its structure, and contribute effectively.

---

## 1. Setup Środowiska

### Prerequisites
- Git
- Python 3.12 (Wymagany ze względu na stabilność Numba/NumPy)
- `venv` (lub Conda)
- Docker & Docker Compose (Wymagane dla AI Assistant - Qdrant/Ollama)

### Kroki instalacji

1.  **Klonowanie repozytorium:**
    ```bash
    git clone git@github.com:labeckimateusz/picker_optimization.git
    cd picker_optimization
    ```

2.  **Tworzenie i aktywacja wirtualnego środowiska:**
    ```bash
    python -m venv .venv
    source .venv/bin/activate
    ```

3.  **Instalacja projektu w trybie edytowalnym:**
    ```bash
    pip install -e .
    ```

4.  **Konfiguracja zmiennych środowiskowych:**
    ```bash
    cp .env.example .env
    # Uzupełnij dane Oracle oraz klucze AI (jeśli używasz zewnętrznych)
    ```

## 2. Struktura Projektu (src-layout)

```
picker_optimization/
├── src/
│   └── liewood_wave_optimizer/    # Core algorytmiczny (Pure Python/Numba)
│       ├── optimization/          # Macierze, VRP, Monotonic
│       ├── wave_planning/         # Logika fal i batchingu
│       └── data/                  # Konwertery i modele
├── app/                           # Interfejs NiceGUI + FastAPI
│   ├── main.py                    # Entry point (FastAPI app)
│   ├── ui/                        # Strony i komponenty NiceGUI
│   └── services/                  # Serwisy integrujące UI z Core
├── config/                        # Konfiguracja YAML (Warehouse/Constraints)
├── data/                          # Dane wejściowe/przetworzone i Vector DB
├── scripts/                       # Ingestacja kodu i dokumentacji do RAG
└── tests/                         # Testy (Pytest)
```

## 3. Uruchamianie Aplikacji

System używa **NiceGUI** serwowanego przez **FastAPI/Uvicorn**.

```bash
# Szybkie uruchomienie z auto-reloadem (zalecane do dev)
./run.sh --reload

# Produkcyjne uruchomienie (Docker)
docker-compose up -d
```
Aplikacja jest dostępna pod adresem: `http://localhost:8080`

## 4. AI Assistant & RAG

Projekt posiada wbudowanego asystenta AI, który przeszukuje kod i dokumentację.

1.  **Uruchom infrastrukturę:** `docker-compose up -d` (odpala Qdrant i Ollama).
2.  **Indeksowanie:**
    ```bash
    # Zaindeksuj dokumentację
    python scripts/data/ingest_knowledge.py
    # Zaindeksuj kod źródłowy
    python scripts/ingest_codebase.py
    ```
3.  **Korzystanie:** Dostępne w UI w zakładce "AI Assistant".

## 5. Konwencje i Standardy

- **Importy**: Zawsze absolutne od `liewood_wave_optimizer`.
- **Typowanie**: Używamy Python Type Hints.
- **Testy**: Każda nowa funkcja musi mieć test w `tests/`. Uruchamiaj `pytest` regularnie.
- **Numba**: Krytyczne algorytmy (jak Macierz Odległości) używają `@jit` dla wydajności. Pamiętaj o kompatybilności z NumPy.
