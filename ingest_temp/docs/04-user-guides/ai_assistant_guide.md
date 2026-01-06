# Przewodnik: AI Assistant (Asystent AI)

**Dla:** Wszyscy użytkownicy aplikacji
**Aplikacja:** Liewood Wave Optimizer
**Adres:** http://localhost:8080/chat

---

## Czym Jest AI Assistant?

AI Assistant to inteligentny asystent, który odpowiada na pytania o aplikację. Możesz zadawać pytania po polsku i otrzymasz konkretne instrukcje krok po kroku.

**Co potrafi:**
- Pokazać gdzie znajdziesz konkretne funkcje w aplikacji
- Wyjaśnić jak wykonać zadanie (np. ustawić wagę fali)
- Podpowiedzieć co zrobić w przypadku problemu
- Odpowiedzieć na pytania o ustawienia

**Czego NIE robi:**
- Nie wykonuje akcji za Ciebie (np. nie uruchamia planowania)
- Nie modyfikuje ustawień
- Nie ma dostępu do danych w bazie

---

## Gdzie Znaleźć AI Assistant

### Metoda 1: Przez menu

1. Otwórz aplikację: http://localhost:8080
2. W menu bocznym (po lewej stronie) znajdź opcję **"Chat"** lub **"AI Assistant"**
3. Kliknij na tę opcję
4. Otwartość się strona czatu z asystentem

### Metoda 2: Bezpośredni link

1. Wpisz w przeglądarce: http://localhost:8080/chat
2. Naciśnij Enter

---

## Jak Zadać Pytanie

### Krok po kroku

1. W polu tekstowym na dole strony wpisz pytanie **po polsku**
2. Kliknij przycisk **"Send"** (niebieski przycisk z ikoną strzałki)
   - LUB naciśnij **Enter** na klawiaturze
3. Poczekaj na odpowiedź (zazwyczaj 5-15 sekund)
4. Odpowiedź pojawi się powyżej pola tekstowego
5. Przeczytaj instrukcje krok po kroku

**Uwaga:** Pierwsze pytanie może trwać dłużej (do 20 sekund) - to normalne.

### Dobre Praktyki

**✅ DOBRE pytania (konkretne):**
- "Gdzie mogę ustawić wagę fali?"
- "Jak uruchomić planowanie fali?"
- "Gdzie eksportować wyniki do Excel?"
- "Co oznacza Max Shipments?"
- "Jak zmienić algorytm?"

**❌ ZŁE pytania (zbyt ogólne):**
- "Pomóż"
- "Co robić?"
- "Aplikacja"
- "Fale"

**Wskazówka:** Im bardziej konkretne pytanie, tym lepsza odpowiedź!

---

## Przykładowe Pytania i Odpowiedzi

### Pytanie 1: "Gdzie mogę ustawić wagę fali?"

**Oczekiwana odpowiedź:**
```
1. Otwórz stronę "Wave Planning"
2. Przewiń do sekcji "Wave Constraints Configuration"
3. Wybierz kartę "B2C Constraints" lub "B2B Constraints"
4. Zmień wartość w polu "Max Weight (kg)"
5. Kliknij "Save Configuration"
```

### Pytanie 2: "Jak uruchomić planowanie fali?"

**Oczekiwana odpowiedź:**
```
1. Otwórz stronę "Wave Planning"
2. W sekcji "Run Wave Planning" wybierz algorytm z listy
3. (Opcjonalnie) Zaznacz "Enable ILS Post-Optimization"
4. Kliknij "Run Wave Planning"
5. Poczekaj na wyniki (5-15 sekund)
```

### Pytanie 3: "Gdzie eksportować wyniki?"

**Oczekiwana odpowiedź:**
```
1. Po zakończeniu planowania fal
2. Znajdź przycisk "Export Waves" pod tabelą wyników
3. Kliknij przycisk
4. Plik Excel zostanie automatycznie pobrany
```

---

## Jak Czytać Odpowiedzi

### Format Odpowiedzi

Asystent zawsze odpowiada w formie **numerowanej listy kroków**:

```
1. Pierwszy krok (co zrobić najpierw)
2. Drugi krok (co zrobić dalej)
3. Trzeci krok (co zrobić na końcu)
```

### Nazwy z Aplikacji

Asystent używa **dokładnych nazw** z aplikacji w cudzysłowie:
- **"Wave Planning"** - nazwa strony
- **"Max Weight (kg)"** - nazwa pola
- **"Save Configuration"** - nazwa przycisku

**Wskazówka:** Jeśli widzisz tekst w cudzysłowie, to dokładna nazwa z UI!

### Uwagi i Ostrzeżenia

Czasami asystent dodaje uwagi:

**Uwaga:** Wartość musi być między 1 a 100 kg.

Te uwagi są ważne - przeczytaj je!

---

## Co Robić Gdy Odpowiedź Nie Pomaga

### Krok 1: Zadaj pytanie bardziej konkretnie

Zamiast: "Jak ustawić fale?"
Spytaj: "Gdzie mogę zmienić maksymalną wagę fali B2C?"

### Krok 2: Podziel pytanie na mniejsze części

Zamiast: "Jak cały proces planowania fal?"
Spytaj osobno:
1. "Jak ustawić ograniczenia fali?"
2. "Jak wybrać algorytm?"
3. "Jak uruchomić planowanie?"

### Krok 3: Sprawdź nazwę funkcji

Jeśli nie wiesz jak nazywa się funkcja:
- Spytaj: "Gdzie znajdę ustawienia wagi?"
- LUB: "Jak zmienić ograniczenia fali?"

---

## Tryby Asystenta

### User Mode (Tryb Operatora) - DOMYŚLNY

**Dla kogo:** Operatorzy magazynu, planiści

**Co dostaniesz:**
- Instrukcje krok po kroku
- Konkretne nazwy przycisków i stron
- Odpowiedzi po polsku
- **BEZ** kodu programistycznego

**Przykład odpowiedzi:**
```
1. Otwórz stronę "Wave Planning"
2. Kliknij "Save Configuration"
```

### IT Mode (Tryb Programisty) - ZAAWANSOWANY

**Dla kogo:** Administratorzy IT, programiści

**Co dostaniesz:**
- Techniczne wyjaśnienia
- Fragmenty kodu
- Ścieżki do plików (np. `app/ui/pages/wave_page.py:1265`)
- Odpowiedzi po angielsku

**Przykład odpowiedzi:**
```
The max weight is configured in app/ui/pages/wave_page.py:1265
via ui.number() component bound to config_form['b2c']['max_weight_kg'].
```

**Uwaga:** Tryb IT jest dostępny tylko dla administratorów.

---

## Ograniczenia AI Assistant

### Co NIE może zrobić:

❌ **Nie wykonuje akcji** - tylko podpowiada co zrobić
❌ **Nie ma dostępu do danych** - nie wie jakie masz zamówienia
❌ **Nie modyfikuje ustawień** - nie zmieni konfiguracji za Ciebie
❌ **Nie uruchamia planowania** - musisz kliknąć przycisk sam

### Co MOŻE zrobić:

✅ **Pokazać gdzie coś znajdziesz** - nazwy stron, przycisków, pól
✅ **Wyjaśnić jak wykonać zadanie** - krok po kroku
✅ **Podpowiedzieć co oznacza** - wyjaśnić nazwy, opcje
✅ **Pomóc w problemach** - wskazać rozwiązanie

---

## Bezpieczeństwo i Prywatność

### Czy AI widzi moje dane?

**NIE.** AI Assistant:
- Nie ma dostępu do bazy danych
- Nie widzi Twoich zamówień
- Nie zna numerów przesyłek
- Nie pamięta poprzednich rozmów

### Co AI widzi?

AI ma dostęp tylko do:
- Dokumentacji aplikacji
- Opisów funkcji
- Nazw stron i przycisków

**To bezpieczne** - AI nie może zobaczyć żadnych wrażliwych danych.

---

## Najczęstsze Problemy

### Odpowiedź trwa bardzo długo (>30 sekund)

**Możliwe przyczyny:**
- Pierwsze pytanie (ładowanie modelu AI)
- Złożone pytanie wymagające analizy

**Rozwiązanie:**
1. Poczekaj do 30 sekund
2. Jeśli brak odpowiedzi - odśwież stronę (F5)
3. Zadaj pytanie ponownie, krócej

### Odpowiedź nie ma sensu

**Możliwe przyczyny:**
- Pytanie zbyt ogólne
- Błąd w tłumaczeniu

**Rozwiązanie:**
1. Zadaj pytanie bardziej konkretnie
2. Użyj dokładnych nazw z aplikacji
3. Podziel pytanie na mniejsze części

### AI pokazuje kod programistyczny

**Przyczyna:** Przypadkowo włączony IT Mode

**Rozwiązanie:**
1. To nie powinno się zdarzyć w User Mode
2. Zadaj pytanie ponownie
3. Jeśli problem się powtarza - zgłoś do IT

### Nie widzę pola do wpisania pytania

**Rozwiązanie:**
1. Przewiń stronę w dół do samego końca
2. Pole tekstowe jest na dole strony
3. Jeśli nadal nie widać - odśwież stronę (F5)

---

## Wskazówki dla Szybszych Odpowiedzi

### 1. Używaj słów kluczowych

**Dobre słowa:**
- "gdzie" (lokalizacja funkcji)
- "jak" (instrukcja)
- "co oznacza" (wyjaśnienie)
- "kiedy" (warunki)

### 2. Podaj nazwę funkcji

Jeśli znasz nazwę:
- "Jak zmienić Max Weight?"
- "Gdzie znajdę Wave Constraints?"

### 3. Wskaż typ fali

Jeśli dotyczy konkretnego typu:
- "...dla fali B2C"
- "...dla fali B2B"

### 4. Wskaż stronę aplikacji

Jeśli wiesz na jakiej stronie:
- "...na stronie Wave Planning"
- "...w AI Assistant"

---

## Historia i Pamięć

### Czy AI pamięta poprzednie pytania?

**NIE.** Każde pytanie jest niezależne. AI nie pamięta:
- Poprzednich pytań
- Poprzednich odpowiedzi
- Twojej historii rozmów

**Wskazówka:** Każde pytanie zadawaj tak, jakby było pierwsze.

---

## Feedback (Informacja Zwrotna)

### Czy odpowiedź była pomocna?

Obecnie aplikacja nie ma przycisku "thumbs up/down".

**Jeśli odpowiedź była nieprzydatna:**
1. Zadaj pytanie inaczej
2. Podziel na mniejsze pytania
3. Użyj innych słów kluczowych

**Jeśli problem się powtarza:**
- Zgłoś do zespołu IT

---

## Przykłady Pytań dla Różnych Zadań

### Konfiguracja Fal

- "Gdzie mogę ustawić wagę fali?"
- "Jak zmienić maksymalną objętość?"
- "Gdzie zmienić liczbę przesyłek?"
- "Co oznacza Max Shipments?"

### Planowanie

- "Jak uruchomić planowanie fali?"
- "Gdzie wybrać algorytm?"
- "Co oznacza ILS Post-Optimization?"
- "Który algorytm jest najlepszy?"

### Wyniki

- "Gdzie eksportować wyniki?"
- "Jak zapisać do Oracle?"
- "Jak zobaczyć mapę trasy?"
- "Co oznacza Distance w wynikach?"

### Opcje

- "Co robi Separate Single/Multi-piece Orders?"
- "Kiedy zaznaczyć Keep Orders Together?"
- "Co to jest Separate by Ship Date?"

---

**Ostatnia aktualizacja:** 2025-12-29
**Wersja aplikacji:** feature/nicegui-modernization
**Port aplikacji:** 8080
