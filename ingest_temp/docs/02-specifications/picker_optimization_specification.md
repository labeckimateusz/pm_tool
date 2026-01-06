# **Specyfikacja Projektu: Optymalizacja Ścieżek Pikingowych dla Magazynu Liewood (LIE)**

## **Informacje Podstawowe**

**Projekt:** Automatyczne Tworzenie i Optymalizacja Fal Kompletacji  
 **Klient:** Logwin Poland \- Magazyn Liewood (LIE)  
 **GLPI:** 20749  
 **Data:** Październik 2025  
 **Wersja:** 2.0  
 **Stack Technologiczny:** Python, OR-Tools, Plotly/Streamlit, Oracle DB

---

## **1\. Cel i Zakres Projektu**

### **1.1 Główny Cel Biznesowy**

Stworzenie systemu automatycznego planowania fal kompletacji, który minimalizuje dystans przebywany przez pikerów w magazynie e-commerce.

### **1.2 Główny KPI**

**Metry pokonane przez pikerów** \- suma dystansów wszystkich tras kompletacyjnych dla danego zestawu zamówień.

### **1.3 Zakres Funkcjonalny**

* Automatyczne grupowanie zamówień w optymalne fale (wózki)  
* Porównanie dwóch polityk konsolidacji zamówień  
* Symulacja różnej liczby wózków/fal dla tego samego zestawu zamówień  
* Wizualizacja rozmieszczenia zamówień na siatce magazynu  
* Wizualizacja optymalnych tras pikingowych  
* Eksport wyników do Oracle (tabele pośrednie) i plików (CSV, JSON, PDF)

---

## **2\. Specyfikacja Magazynu**

### **2.1 Parametry Fizyczne**

**Layout magazynu:**

* **Liczba alejek:** 17 (numerowane 1-17)  
* **Moduły paletowe na alejkę:** 27  
* **Długość modułu paletowego:** 2,8 m  
* **Szerokość między środkami alejek:** 3,35 m  
* **Offset na czołach alejek:** 1,6 m (z każdej strony)  
* **Przejścia dodatkowe:** Brak (lub ograniczone ze względów BHP)

**Punkt startowy:**

* Piker startuje od packstation (front magazynu)  
* Lokalizacje numerowane od frontu w głąb

### **2.2 Klasy Miejsc Magazynowych**

| Klasa Miejsca | Typ | Miejsca/Moduł | Uwagi |
| ----- | ----- | ----- | ----- |
| LIE ZBIORKA PALETY | Paletowe | 3 | Baza dla wysokiego składowania |
| LIE ZBIORKA POLOWKOWE | Półpaletowe | 4 | Do weryfikacji |
| LIE ZBIORKA REGALY KARTONOWE | Kartonowe | 6 | Adaptacja do e-commerce |
| LIE POSADZKA | Poziom 0 | 3 | Podłoga, poziom zbierania |

### **2.3 Problem Mapowania Lokalizacji**

**Nomenklatura systemowa WMS:**

* Format: `WW{magazyn}-{alejka}-{poziom}-{numer_miejsca}`  
* Przykład: `WW1-12-A-068`  
  * `WW1` \= magazyn  
  * `12` \= alejka  
  * `A` \= poziom (A \= podłoga/picking level)  
  * `068` \= numer miejsca (porządkowy)

**Problem do rozwiązania:** Lokalizacje kartonowe (6 pozycji/moduł) używają tej samej numeracji porządkowej co paletowe (3 pozycje/moduł), ale fizycznie zajmują te same moduły bazowe.

**Przykład dylematu:**

Fizyczny moduł bazowy (paletowy):  
└─ WW1-12-A-068, WW1-12-A-067, WW1-12-A-066 (3 pozycje paletowe)

Ten sam moduł jako kartonowy:  
└─ WW1-12-A-068, WW1-12-A-067, WW1-12-A-066,   
   WW1-12-A-065, WW1-12-A-064, WW1-12-A-063 (6 pozycji kartonowych)

Rzeczywistość fizyczna:  
├─ Moduł \#1: zawiera pozycje 068, 067 (kartonowe)  
├─ Moduł \#2: zawiera pozycje 066, 065 (kartonowe)  
└─ Moduł \#3: zawiera pozycje 064, 063 (kartonowe)

**Wymagana konwersja:**

1. Z danych WMS mamy: `sp_nr`, `sp_class`, `cardinal_nr` (globalny numer porządkowy), `aisle_nr`  
2. Musimy obliczyć: współrzędne (x, y) w metrach reprezentujące rzeczywistą pozycję w magazynie  
3. Algorytm:  
   * Użyj `cardinal_nr` i `sp_class` do określenia fizycznego modułu  
   * Oblicz odległość Y \= offset \+ (numer\_modułu \- 1\) × długość\_modułu \+ połowa\_długości  
   * Oblicz pozycję X \= (numer\_alejki \- 1\) × szerokość\_alejki  
4. Uwzględnij miejsca nieaktywne (blokowane dla wyrównania numeracji)

---

## **3\. Typy Fal i Ograniczenia**

### **3.1 Fala SWC (Sorter With Consolidation)**

**Przeznaczenie:** Zamówienia wielosztukowe

* Więcej niż 1 SKU w zamówieniu, LUB  
* Więcej niż 1 sztuka tego samego SKU

**Proces:**

Zbieranie → Wózek → Sorter → Konsolidacja → Pakowanie

**Ograniczenia:**

* **Kanał B2B:** Max 6 zamówień na falę  
* **Kanał B2C:** Max 20 zamówień na falę  
* **Objętość:** Max 1 m³ (1000 litrów) na wózek  
* **Waga:** \~500 kg (do weryfikacji)

### **3.2 Fala POZA SORTEREM (Non-Sorter)**

**Przeznaczenie:** Zamówienia jednosztukowe

* Dokładnie 1 SKU × 1 sztuka

**Proces:**

Zbieranie → Wózek → Bezpośrednio Pakowanie (omija sorter)

**Ograniczenia:**

* Identyczne jak SWC (6/20 zamówień, 1 m³)

**Korzyść:** Odciążenie sortera, szybsza ścieżka

### **3.3 Fala SOP (Special Order Processing)**

**Przeznaczenie:** Zamówienia specjalne (paletowe, duże ilości, 1 odbiorca)

**Uwaga:** Poza zakresem automatycznej optymalizacji w tej fazie projektu

### **3.4 Parametry Wózka Pikerskiego**

**Kluczowa zasada: 1 fala \= 1 wózek**

| Parametr | Wartość | Uwagi |
| ----- | ----- | ----- |
| Objętość użyteczna | 1 m³ (1000 L) | Twardy limit |
| Waga maksymalna | \~500 kg | Do weryfikacji z operacjami |
| Max zamówień B2C | 20 | Limit nośników/pozycji |
| Max zamówień B2B | 6 | Większe zamówienia |

---

## **4\. Polityki Konsolidacji Zamówień**

### **4.1 POLITYKA 1: Rozdzielne Fale (Status Quo)**

**Zasada:**

* Zamówienia jednosztukowe (`order_kind = 'S'`) → Tylko fale **POZA SORTEREM**  
* Zamówienia wielosztukowe (`order_kind = 'M'`) → Tylko fale **SWC**  
* Fale każdego typu planowane całkowicie osobno

**Proces tworzenia fal:**

1. Podziel zamówienia na dwa zbiory według `order_kind`  
2. Dla zamówień jednosztukowych: utwórz fale POZA SORTEREM  
3. Dla zamówień wielosztukowych: utwórz fale SWC  
4. Nie mieszaj typów w jednej fali

**Zalety:**

* Zgodność z obecnym workflow WMS  
* Prostota procesowa  
* Jednosztukowe omijają wąskie gardło (sorter)

**Wady:**

* Więcej wózków/fal potrzebnych  
* Suboptymalne wykorzystanie pojemności  
* Duplikacja tras (te same alejki odwiedzane wielokrotnie)  
* Więcej metrów pokonanych

### **4.2 POLITYKA 2: Konsolidacja (Optymalizacja)**

**Zasada:**

* Zamówienia jednosztukowe **MOGĄ** być dodane do fal SWC  
* Zamówienia wielosztukowe → Tylko fale SWC (jak poprzednio)  
* Algorytm decyduje o optymalnym miksie w ramach ograniczeń  
* Wszystkie zamówienia przechodzą przez sorter

**Proces tworzenia fal:**

1. Potraktuj wszystkie zamówienia jako kandydatów do fal SWC  
2. Algorytm optymalizacyjny grupuje mieszane zamówienia  
3. Priorytet: minimalizacja dystansu przy zachowaniu ograniczeń  
4. Możliwe wyniki:  
   * Fala z 15 wielosztukowych \+ 5 jednosztukowych  
   * Fala z 20 jednosztukowych (jeśli optymalne)  
   * Fala z 8 wielosztukowych (jeśli wypełnia objętość)

**Zalety:**

* Potencjalnie 20-30% mniej fal  
* Lepsze wykorzystanie objętości wózka  
* Mniej metrów pokonanych (optymalizacja globalna)  
* Mniej tras \= mniej czasu \= wyższa produktywność

**Wady:**

* Zamówienia jednosztukowe muszą przejść przez sorter (dodatkowy krok)  
* Większe obciążenie sortera  
* Wymaga zmian w konfiguracji WMS  
* Bardziej złożona logistyka

### **4.3 Metryki Porównawcze**

Dla każdej polityki należy obliczyć i porównać:

| Metryka | Opis | Jednostka |
| ----- | ----- | ----- |
| **Suma metrów** | Całkowity dystans wszystkich tras | m (KPI główny) |
| Liczba fal | Ile wózków potrzebnych | sztuki |
| Średni dystans/fala | Średnia długość trasy | m |
| Mediana dystansu/fala | Mediana długości trasy | m |
| Wykorzystanie objętości | Średnie zapełnienie wózka | % |
| Średnia zamówień/fala | Ile zamówień na wózek | sztuki |
| Alejki odwiedzone | Unikalne alejki w całym zestawie | sztuki |
| Czas obliczeń | Wydajność algorytmu | sekundy |
| Redukcja metrów | Względem POLITYKI 1 | % |
| Redukcja fal | Względem POLITYKI 1 | % |

---

## **5\. Źródła Danych**

### **5.1 Baza Danych Oracle**

**Schemat:** `IFC_L4S` (interfejs Logwin ↔ Qguar)

**Główne źródła danych:**

#### **Zamówienia do planowania**

Tabele źródłowe:  
\- SH\_SHIPMENTS\_EXT (nagłówki wysyłek)  
\- SH\_SHIP\_ITEMS (pozycje wysyłek)  
\- SORV\_FRM\_ORDERS (zlecenia wydania)  
\- SHV\_FRM\_SHIPMENTS (widok wysyłek)  
\- QCM\_CUSTOMERS (odbiorcy, kanał B2B/B2C)  
\- QCM\_PRODUCTS (produkty)

Kluczowe pola:  
\- shipment\_id: ID wysyłki (unikalne)  
\- order\_kind: 'S' \= jednosztukowe, 'M' \= wielosztukowe  
\- order\_type\_nr: Typ zlecenia  
\- channel: 'B2B' lub 'B2C'  
\- date\_shipping: Data planowanego załadunku  
\- status: 'ED' \= w edycji (gotowe do planowania)  
\- product\_nr: Numer artykułu  
\- bu\_quantity: Ilość do zebrania

#### **Stock z lokalizacjami**

Tabele źródłowe:  
\- LU\_CONTENTS\_FAST (zawartość jednostek ładunkowych)  
\- LOAD\_UNITS\_FAST (jednostki ładunkowe)  
\- STORAGEPLACES (miejsca magazynowe)  
\- SP\_CLASSES (klasy miejsc)  
\- QWH\_LUC\_RES (rezerwacje stocku)

Kluczowe pola:  
\- product\_nr: Numer artykułu  
\- sp\_nr: Numer miejsca (np. 'WW1-12-A-068')  
\- sp\_class: Klasa miejsca ('LIE ZBIORKA...')  
\- cardinal\_nr: Globalny numer porządkowy  
\- aisle\_nr: Numer alejki  
\- available\_quantity: Ilość dostępna (po odliczeniu rezerwacji)  
\- sp\_status: 'A' \= aktywne

#### **Wymiary produktów (ITEM\_MASTER)**

Pola:  
\- product\_nr: Numer artykułu  
\- product\_name: Nazwa  
\- length\_cm: Długość \[cm\]  
\- width\_cm: Szerokość \[cm\]  
\- height\_cm: Wysokość \[cm\]  
\- volume\_l: Objętość \[litry\] (może być NULL → oblicz z wymiarów)  
\- weight\_kg: Waga jednostkowa \[kg\]  
\- pack\_type: Typ opakowania (CARTON/PALLET/HALF\_PALLET)  
\- owner\_nr: 'LIE'

**Formuła objętości (jeśli brak w VOLUME\_L):**

volume\_l \= (length\_cm × width\_cm × height\_cm) / 1000

### **5.2 Tabele Pośrednie (Output)**

#### **IFC\_L4S.SH\_SHIP\_WAVES**

Nagłówki fal utworzonych przez system Logwin

| Kolumna | Typ | Opis |
| ----- | ----- | ----- |
| SW\_ID | NUMBER | ID fali (nadaje Logwin) |
| SW\_NR | VARCHAR2(25) | Numer fali (nadaje Qguar po imporcie) |
| WAVE\_TYPE | VARCHAR2(20) | 'NS' (POZA SORTEREM), 'SWC', 'SOP', 'BTQ' |
| FIRM\_NR | VARCHAR2(10) | 'LIE' |
| INFO | VARCHAR2(255) | Opis (np. 'POLITYKA 2, Algorytm OR-Tools') |
| STATUS | VARCHAR2(10) | 'CR'/'OK'/'CF'/'ER' |
| LOG | VARCHAR2(255) | Komunikaty błędów (wypełnia Qguar) |
| LM\_DATE | DATE | Data utworzenia/przetworzenia |
| COM1 | VARCHAR2(255) | Komentarz opcjonalny |
| Q\_SW\_ID | NUMBER | ID fali w systemie Qguar (wypełnia Qguar) |

**Przepływ statusów:**

1. **CR** (Created) \- Fala utworzona przez Logwin, w trakcie dodawania wysyłek  
2. **OK** (Ready) \- Fala gotowa do pobrania przez Qguar  
3. **CF** (Confirmed) \- Fala pobrana i przetworzona pomyślnie przez Qguar  
4. **ER** (Error) \- Błąd podczas przetwarzania

#### **IFC\_L4S.SH\_SHIP\_WAVE\_ITEMS**

Wysyłki przypisane do fal

| Kolumna | Typ | Opis |
| ----- | ----- | ----- |
| SW\_ID | NUMBER | FK do SH\_SHIP\_WAVES |
| SHIPMENT\_ID | NUMBER | ID wysyłki |
| COM1 | VARCHAR2(255) | Komentarz (wypełnia Qguar przy błędach) |
| LOG | VARCHAR2(255) | Dodatkowy log |

#### **IFC\_L4S.SH\_SHIP\_WAVE\_ITEMS\_DEL**

Wysyłki odrzucone (identyczna struktura jak powyżej)

**Powody odrzucenia (wypełnia Qguar):**

* Brak dostępnego stocku  
* Wysyłka już w innej fali  
* Błędny status wysyłki (nie 'ED')  
* Niezgodność typu wysyłki z typem fali  
* Inny właściciel towaru

---

## **6\. Algorytmy Optymalizacji**

### **6.1 Algorytm Bazowy (Michał Dombek)**

**Typ:** Heurystyka oparta o ostatnią alejkę

**Zasada:**

1. Dla każdej wysyłki znajdź lokalizacje wszystkich produktów  
2. Określ **ostatnią alejkę** \= najwyższy numer alejki, w której znajdują się produkty  
3. Sortuj wysyłki według numeru ostatniej alejki (rosnąco)  
4. Grupuj wysyłki sekwencyjnie w fale:  
   * Dodawaj kolejne wysyłki dopóki:  
     * Objętość ≤ 1000 L  
     * Liczba wysyłek ≤ limit (6 lub 20\)  
     * (Opcjonalnie) Max alejka \- Min alejka ≤ próg (np. 4-5 alejek)

**Zalety:**

* Bardzo prosty i szybki  
* Nie wymaga szczegółowej mapy magazynu  
* Działa na surowych danych z WMS  
* Łatwy w debugowaniu

**Wady:**

* Ignoruje produkty w alejkach pośrednich  
* Nie optymalizuje rzeczywistego dystansu  
* Nie uwzględnia kolejności zbierania w ramach fali  
* Może generować suboptymalne grupy

**Przykład:**

Wysyłka A: produkty w alejkach 2, 5, 7 → ostatnia alejka \= 7  
Wysyłka B: produkty w alejkach 1, 3 → ostatnia alejka \= 3  
Wysyłka C: produkty w alejkach 6, 8 → ostatnia alejka \= 8

Sortowanie: B(3), A(7), C(8)  
Fala 1: B, A (objętość OK)  
Fala 2: C (samodzielnie)

### **6.2 Algorytm z Matrycą Odległości**

**Typ:** Optymalizacja oparta o rzeczywiste dystanse

**Wymagania wstępne:**

1. Konwersja wszystkich lokalizacji WMS → współrzędne (x, y)  
2. Budowa macierzy odległości między wszystkimi lokalizacjami  
3. Dla każdej wysyłki: lista lokalizacji do odwiedzenia

**Proces:**

**Krok 1: Budowa macierzy odległości**

* Zastosuj metrykę Manhattan (dystans prostokątny): `d = |x₂ - x₁| + |y₂ - y₁|`  
* Macierz n×n, gdzie n \= liczba unikalnych lokalizacji w stocku  
* Format: NumPy array lub scipy.sparse (jeśli \>10000 lokalizacji)

**Krok 2: Dla każdej wysyłki oblicz optymalną trasę (TSP)**

* Problem: Travelling Salesman Problem dla lokalizacji w wysyłce  
* Algorytm: Nearest Neighbor lub 2-opt  
* Start: pierwsza lokalizacja (najbliższa frontowi)  
* Zwróć: uporządkowaną listę lokalizacji \+ całkowity dystans

**Krok 3: Grupowanie wysyłek w fale**

* **Metoda 1 (Greedy):**  
  * Sortuj wysyłki według dystansu trasy (najkrótsze pierwsze)  
  * Dodawaj sekwencyjnie do fali sprawdzając ograniczenia  
  * Gdy fala pełna, rozpocznij nową  
* **Metoda 2 (Bin Packing):**  
  * Traktuj jako 2D Bin Packing Problem  
  * Wymiary: objętość \+ dystans  
  * Algorytmy: First Fit Decreasing, Best Fit Decreasing

**Zalety:**

* Uwzględnia rzeczywiste dystanse  
* Optymalizuje trasę w ramach każdej wysyłki  
* Dokładniejsze oszacowanie KPI

**Wady:**

* Wymaga dokładnej konwersji lokalizacji  
* Wolniejszy niż algorytm bazowy  
* Nie optymalizuje globalnie (inter-wave)

### **6.3 Algorytm OR-Tools (Rekomendowany)**

**Typ:** Vehicle Routing Problem (VRP) z ograniczeniami

**Model matematyczny:**

**Problem:** Capacitated VRP z wieloma lokalizacjami na zamówienie

**Zmienne decyzyjne:**

* `x[i][v]` ∈ {0,1}: czy wysyłka `i` przypisana do wózka (vehicle) `v`  
* `order[i][j]`: kolejność odwiedzenia lokalizacji

**Funkcja celu:**

Minimize: Σ(v) distance(route\[v\])

**Ograniczenia:**

1. Każda wysyłka w dokładnie jednym wózku: `Σ(v) x[i][v] = 1`  
2. Pojemność wózka: `Σ(i) volume[i] × x[i][v] ≤ 1000 L`  
3. Liczba wysyłek: `Σ(i) x[i][v] ≤ max_shipments[channel]`  
4. (POLITYKA 1\) Rozdzielenie typów:  
   * Jeśli `order_kind[i] = 'S'` → wózek `v` typu POZA SORTEREM  
   * Jeśli `order_kind[i] = 'M'` → wózek `v` typu SWC  
5. (POLITYKA 2\) Brak ograniczenia typu, wszystkie wózki \= SWC

**Implementacja w OR-Tools:**

* Użyj `RoutingIndexManager` i `RoutingModel`  
* Callback funkcja dla macierzy odległości  
* Dimension dla objętości (`AddDimensionWithVehicleCapacity`)  
* Dimension dla liczby przystanków (count)  
* Search parameters: First Solution Strategy \= PATH\_CHEAPEST\_ARC  
* Local Search: Guided Local Search lub Simulated Annealing

**Zalety:**

* Optymalizacja globalna (wszystkie fale razem)  
* Natywna obsługa ograniczeń  
* Solidny solver przemysłowy  
* Elastyczny (łatwo dodać nowe constrainty)

**Wady:**

* Bardziej złożony w implementacji  
* Czas obliczeń rośnie z liczbą zamówień (praktyczny limit \~500-1000)  
* Wymaga dokładnego modelowania problemu

### **6.4 Algorytmy Zaawansowane (Opcjonalne, Przyszłość)**

**K-Means Clustering:**

* Klasteryzuj wysyłki według lokalizacji produktów  
* Każdy klaster \= strefa magazynu  
* Każda strefa \= dedykowany piker/wózek  
* Użycie: spatial.cluster.KMeans z scikit-learn

**Genetic Algorithm:**

* Osobnik \= przypisanie wysyłek do fal  
* Fitness \= suma dystansów wszystkich tras  
* Operatory: crossover, mutation  
* Biblioteka: DEAP (Distributed Evolutionary Algorithms in Python)

**Simulated Annealing:**

* Lokalny search z akceptacją gorszych rozwiązań  
* Temperatura początkowa wysoka → niska  
* Użycie jako meta-heurystyka dla OR-Tools

---

## **7\. Wizualizacja i Interfejs Użytkownika**

### **7.1 Technologia**

**Framework:** Streamlit (rekomendacja) lub Plotly Dash

**Dlaczego Streamlit:**

* Bardzo szybki prototyping  
* Zero HTML/CSS/JS (czysty Python)  
* Wbudowana interaktywność  
* Łatwa integracja z Plotly  
* Dobre dla aplikacji wewnętrznych

**Alternatywa Dash:**

* Bardziej elastyczny layout  
* Lepszy dla produkcyjnych dashboardów  
* Wymaga więcej kodu

### **7.2 Struktura Aplikacji**

**Strona główna: Panel Kontrolny**

**Sekcja: Parametry Wejściowe**

* Data załadunku (zakres): `date_from`, `date_to`  
* Kanał: B2B / B2C / Oba  
* Typ zamówień: Wszystkie / Tylko jednosztukowe / Tylko wielosztukowe  
* Polityka: POLITYKA 1 / POLITYKA 2 / Porównaj obie  
* Algorytm optymalizacji:  
  * Bazowy (Michał Dombek)  
  * Macierz odległości \+ Greedy  
  * OR-Tools VRP  
* Liczba wózków/fal: Auto / Ręcznie (slider 1-50)  
* Ograniczenia (edytowalne):  
  * Max objętość wózka: 1000 L  
  * Max zamówień B2C: 20  
  * Max zamówień B2B: 6

**Sekcja: Akcje**

* Przycisk: "Załaduj Dane z Oracle"  
* Przycisk: "Uruchom Optymalizację"  
* Przycisk: "Porównaj Polityki"  
* Przycisk: "Zapisz do Oracle"  
* Przycisk: "Eksportuj Raport (PDF)"

### **7.3 Strona: Mapa Magazynu**

**Wizualizacja 2D:**

* Osie: X \= alejki (0-17), Y \= głębokość (0-80m)  
* Prostokąty reprezentujące alejki (szare tło)  
* Punkty (scatter) reprezentujące lokalizacje z produktami

**Warstwy (toggle on/off):**

* Wszystkie lokalizacje aktywne (szare kropki)  
* Lokalizacje z zamówieniami do planowania (kolorowe)  
* Podział kolorów według:  
  * Klasy miejsca (paletowe/kartonowe/półkowe)  
  * Wysyłki (każda wysyłka innym kolorem)  
  * Fali (po optymalizacji, każda fala innym kolorem)

**Interaktywność:**

* Hover: Tooltip z informacjami  
  * Numer miejsca (sp\_nr)  
  * Klasa miejsca  
  * Produkty w tym miejscu  
  * Wysyłka(i) zawierająca te produkty  
* Click na punkt: Podświetl wszystkie lokalizacje tej wysyłki  
* Zoom/Pan (wbudowane w Plotly)  
* Slider filtrowania według alejki

**Sidebar kontrolki:**

* Filtr: Pokaż tylko alejki X-Y  
* Checkbox: Pokaż trasy pikingowe (linie)  
* Checkbox: Numeruj kolejność zbierania  
* Select: Wybierz falę do wyświetlenia (dropdown)

### **7.4 Strona: Wizualizacja Tras**

**Po lewej: Lista fal**

* Tabela z falami: ID, Typ, Liczba wysyłek, Objętość, Dystans  
* Click na wiersz → wyświetl trasę po prawej

**Po prawej: Mapa trasy**

* Bazowa mapa magazynu  
* Linia czerwona łącząca lokalizacje w kolejności zbierania  
* Markery numerowane (1, 2, 3, ...)  
* Start/Stop (zielona/czerwona flaga)

**Metryki trasy (pod mapą):**

* Całkowity dystans: XXX m  
* Liczba lokalizacji: XX  
* Unikalne alejki: X, X, X, ...  
* Szacowany czas: XX min (przy założeniu 1 m/s)  
* Wykorzystanie objętości: XX% (bar chart)

**Animacja (opcjonalna):**

* Przycisk: "Odtwórz Trasę"  
* Animacja pikrera przesuwającego się po trasie  
* Parametr prędkości: slider

### **7.5 Strona: Porównanie Polityk**

**Layout: 2 kolumny (POLITYKA 1 | POLITYKA 2\)**

**Sekcja górna: Metryki kluczowe (KPI cards)**

| POLITYKA 1 | POLITYKA 2 |
| ----- | ----- |
| 🚛 Fal: 15 | 🚛 Fal: 12 (-20%) |
| 📏 Metrów: 4,250 m | 📏 Metrów: 3,180 m (-25%) |
| 📦 Śr. wysyłek/fala: 12 | 📦 Śr. wysyłek/fala: 15 |
| 📊 Śr. wykorzystanie: 72% | 📊 Śr. wykorzystanie: 89% |

**Sekcja: Tabela szczegółowa** Wszystkie fale obu polityk z metrykami

**Sekcja: Wykresy porównawcze**

1. **Histogram dystansów:**

   * Oś X: Dystans trasy \[m\]  
   * Oś Y: Liczba fal  
   * 2 histogramy nałożone (różne kolory)  
2. **Box plot dystansów:**

   * 2 pudełka obok siebie  
   * Pokazuje medianę, kwartyle, outliers  
3. \*\*Scatter: Dystans vs Liczba wysy

łek:\*\*

* Oś X: Liczba wysyłek w fali  
* Oś Y: Dystans trasy \[m\]  
* 2 serie punktów (różne kolory/kształty)  
* Linia trendu dla każdej polityki  
4. **Heatmapa wykorzystania alejek:**

   * Macierz 2×17 (2 polityki × 17 alejek)  
   * Kolor intensywności \= ile razy alejka była odwiedzona  
   * Pokazuje koncentrację ruchu  
5. **Wykres kumulacyjny metrów:**

   * Oś X: Numer fali (chronologicznie)  
   * Oś Y: Skumulowana suma metrów  
   * 2 linie (polityki)  
   * Pokazuje jak szybko rośnie dystans  
6. **Wykorzystanie objętości (violin plot):**

   * Rozkład wykorzystania wózka \[%\]  
   * Pokazuje czy fale są dobrze wypełnione

**Sekcja: Statystyki szczegółowe** Tabela z testami statystycznymi:

* T-test dla różnicy średnich dystansów  
* Mann-Whitney U test (nieparametryczny)  
* p-value, confidence interval  
* Interpretacja: "Redukcja dystansu jest statystycznie istotna (p\<0.01)"

**Sekcja: Rekomendacja** Automatycznie wygenerowana rekomendacja na podstawie wyników:

✅ REKOMENDACJA: POLITYKA 2

Uzasadnienie:  
\- Redukcja metrów o 1,070 m (25.2%)  
\- Redukcja liczby fal o 3 (20.0%)  
\- Lepsze wykorzystanie wózków (+17 p.p.)  
\- Czas obliczeń akceptowalny (3.2s)

Uwaga: Wymaga dostosowania WMS do obsługi jednosztukowych przez sorter.  
Szacowany ROI: 6-8 miesięcy przy obecnym wolumenie.

### **7.6 Strona: Symulacja Liczby Wózków**

**Cel:** Pokazać jak KPI zmieniają się w funkcji liczby dostępnych wózków

**Input:**

* Slider: Liczba wózków (1-50)  
* Checkbox: Uwzględnij ograniczenia (objętość, max wysyłek)

**Process:**

* Uruchom optymalizację dla N wózków  
* Zbierz metryki

**Output: Wykresy**

1. **Krzywa dystansu vs liczba wózków:**

   * Oś X: Liczba wózków  
   * Oś Y: Suma metrów  
   * Oczekiwana tendencja: Więcej wózków \= mniej metrów (do pewnego punktu)  
   * Punkt przegięcia (knee point) \= optymalna liczba wózków  
2. **Trade-off: Metry vs Koszty:**

   * Oś X: Liczba wózków  
   * Oś Y1: Suma metrów (linia)  
   * Oś Y2: Koszt operacyjny (linia, inne kolory)  
   * Koszt \= (liczba wózków × koszt\_wózka) \+ (metry × koszt\_metra)  
   * Pokazuje sweet spot  
3. **Wykorzystanie wózków:**

   * Oś X: Liczba wózków  
   * Oś Y: Średnie wykorzystanie objętości \[%\]  
   * Pokazuje czy wózki są dobrze wypełnione

**Interpretacja:**

Optymalna liczba wózków: 12

Przy 12 wózkach:  
\- Suma metrów: 3,180 m  
\- Średnie wykorzystanie: 89%  
\- Wszystkie zamówienia zrealizowane

Zwiększenie do 15 wózków:  
\- Redukcja metrów tylko o 2% (3,117 m)  
\- Spadek wykorzystania do 71%  
\- Niezasadne ekonomicznie

---

## **8\. Przepływ Pracy (Workflow)**

### **8.1 Workflow Użytkownika (Planer/Lider)**

**Krok 1: Przygotowanie**

1. Otwórz aplikację Streamlit  
2. Wybierz zakres dat (np. jutro, następny tydzień)  
3. Wybierz kanał (B2C, B2B, lub oba)  
4. Kliknij "Załaduj Dane z Oracle"  
5. System pokazuje podsumowanie:  
   * Liczba zamówień do zaplanowania: 247  
   * Jednosztukowe: 89 (36%)  
   * Wielosztukowe: 158 (64%)  
   * Całkowita objętość: 1,847 L  
   * Szacowana liczba wózków (min): 2

**Krok 2: Wizualizacja danych wejściowych**

1. Przejdź do zakładki "Mapa Magazynu"  
2. Zobacz rozmieszczenie zamówień  
3. Identyfikuj "gorące strefy" (alejki z największą koncentracją)  
4. Opcjonalnie: Filtruj po alejkach, typach produktów

**Krok 3: Optymalizacja \- Scenariusz A (Szybki)**

1. Wróć do "Panel Kontrolny"  
2. Wybierz:  
   * Polityka: POLITYKA 2 (konsolidacja)  
   * Algorytm: OR-Tools VRP  
   * Liczba wózków: Auto  
3. Kliknij "Uruchom Optymalizację"  
4. Poczekaj (loading spinner) \~5-10 sekund  
5. System pokazuje wyniki:  
   * Utworzone fale: 12  
   * Suma metrów: 3,180 m  
   * Czas obliczeń: 7.3s

**Krok 4: Optymalizacja \- Scenariusz B (Porównawczy)**

1. Wybierz "Porównaj Polityki"  
2. Kliknij "Uruchom Optymalizację"  
3. System uruchamia obie polityki równolegle  
4. Przejdź do zakładki "Porównanie Polityk"  
5. Analizuj różnice, wykresy, statystyki  
6. Przeczytaj automatyczną rekomendację

**Krok 5: Przegląd tras**

1. Przejdź do zakładki "Wizualizacja Tras"  
2. Kliknij na wybraną falę z listy  
3. Zobacz trasę na mapie magazynu  
4. Sprawdź metryki (dystans, alejki, wykorzystanie)  
5. Opcjonalnie: Odtwórz animację trasy

**Krok 6: Akceptacja i eksport**

1. Wróć do "Panel Kontrolny"  
2. Jeśli wyniki OK, kliknij "Zapisz do Oracle"  
3. System zapisuje fale do tabel pośrednich:  
   * Status: 'CR' (w trakcie tworzenia)  
4. System automatycznie zmienia status na 'OK' po zapisaniu  
5. Qguar automatycznie pobierze fale (Job co 5 min)  
6. Opcjonalnie: Kliknij "Eksportuj Raport (PDF)"  
   * Generuje raport z wykresami, metrykami, zaleceniami  
   * Zapisuje lokalnie lub wysyła emailem

**Krok 7: Monitoring (w Qguar)**

1. Otwórz Qguar WMS  
2. Przejdź do spreadu "Fale Wysyłek"  
3. Filtruj po "Numer fali klienta" (SW\_NR)  
4. Sprawdź status fal:  
   * CF \= potwierdzone, zlecenia transportowe utworzone  
   * ER \= błąd (sprawdź pole LOG)  
5. Jeśli błędy, popraw dane i ponownie zapisz

### **8.2 Workflow Techniczny (System)**

**Pipeline danych:**

┌─────────────────────────────────────────────────────┐  
│  1\. DATA EXTRACTION (Oracle → Pandas)               │  
│     \- fetch\_shipments(date\_from, date\_to)           │  
│     \- fetch\_stock\_with\_locations()                  │  
│     \- fetch\_item\_master()                           │  
└────────────────┬────────────────────────────────────┘  
                 │  
┌────────────────▼────────────────────────────────────┐  
│  2\. DATA PREPROCESSING                               │  
│     \- aggregate\_shipments() → summary per shipment  │  
│     \- calculate\_volumes() → total volume\_l          │  
│     \- find\_locations\_for\_products() → list of sp\_nr│  
│     \- validate\_stock() → check availability         │  
└────────────────┬────────────────────────────────────┘  
                 │  
┌────────────────▼────────────────────────────────────┐  
│  3\. LOCATION CONVERSION                              │  
│     \- convert\_to\_coordinates(sp\_nr, sp\_class)       │  
│     \- build\_distance\_matrix() → NxN numpy array     │  
│     \- create\_location\_index() → {sp\_nr: idx}        │  
└────────────────┬────────────────────────────────────┘  
                 │  
┌────────────────▼────────────────────────────────────┐  
│  4\. POLICY SELECTION                                 │  
│     POLITYKA 1:                                      │  
│     ├─ split\_by\_order\_kind() → single, multi        │  
│     ├─ optimize(single) → waves POZA SORTEREM       │  
│     └─ optimize(multi) → waves SWC                  │  
│                                                      │  
│     POLITYKA 2:                                      │  
│     └─ optimize(all) → waves SWC (mixed)            │  
└────────────────┬────────────────────────────────────┘  
                 │  
┌────────────────▼────────────────────────────────────┐  
│  5\. OPTIMIZATION (Algorithm)                         │  
│     Bazowy:                                          │  
│     ├─ sort\_by\_max\_aisle()                          │  
│     └─ greedy\_grouping(constraints)                 │  
│                                                      │  
│     OR-Tools:                                        │  
│     ├─ create\_routing\_model()                       │  
│     ├─ add\_distance\_callback()                      │  
│     ├─ add\_capacity\_dimension(1000L)                │  
│     ├─ add\_count\_dimension(max\_shipments)           │  
│     ├─ set\_search\_parameters()                      │  
│     └─ solve() → solution                           │  
└────────────────┬────────────────────────────────────┘  
                 │  
┌────────────────▼────────────────────────────────────┐  
│  6\. SOLUTION EXTRACTION                              │  
│     \- extract\_waves(solution) → list of wave dicts  │  
│     \- calculate\_route\_distances()                   │  
│     \- calculate\_metrics() → KPIs                    │  
│     \- validate\_constraints() → check all OK         │  
└────────────────┬────────────────────────────────────┘  
                 │  
┌────────────────▼────────────────────────────────────┐  
│  7\. VISUALIZATION                                    │  
│     \- plot\_warehouse\_map(waves)                     │  
│     \- plot\_routes(wave\_id)                          │  
│     \- plot\_comparison(policy1, policy2)             │  
│     \- generate\_report(results)                      │  
└────────────────┬────────────────────────────────────┘  
                 │  
┌────────────────▼────────────────────────────────────┐  
│  8\. EXPORT TO ORACLE                                 │  
│     For each wave:                                   │  
│     ├─ INSERT INTO SH\_SHIP\_WAVES (STATUS='CR')      │  
│     ├─ INSERT INTO SH\_SHIP\_WAVE\_ITEMS (all items)   │  
│     └─ UPDATE SH\_SHIP\_WAVES SET STATUS='OK'         │  
└─────────────────────────────────────────────────────┘  
                 │  
┌────────────────▼────────────────────────────────────┐  
│  9\. QGUAR PROCESSING (Automated Jobs)                │  
│     Job 1: shp\_ship\_waves\_gen.generate\_auto          │  
│     ├─ Fetch waves WHERE STATUS='OK'                │  
│     ├─ Validate shipments                           │  
│     ├─ Create wave in Qguar                         │  
│     └─ UPDATE STATUS='CF' or 'ER'                   │  
│                                                      │  
│     Job 2: shp\_ship\_waves\_gen.plan\_wave\_auto         │  
│     ├─ Fetch waves WHERE STATUS='CF' AND auto=true  │  
│     ├─ Generate transport orders (UZ)               │  
│     └─ Activate wave for picking                    │  
└─────────────────────────────────────────────────────┘

---

## **9\. Technologia i Narzędzia**

### **9.1 Stack Technologiczny**

**Język:** Python 3.10+

**Biblioteki kluczowe:**

| Biblioteka | Wersja | Zastosowanie |
| ----- | ----- | ----- |
| **pandas** | ≥2.0 | Manipulacja danymi, DataFrames |
| **numpy** | ≥1.24 | Obliczenia numeryczne, macierze |
| **oracledb** | ≥2.0 | Połączenie z Oracle DB (następca cx\_Oracle) |
| **ortools** | ≥9.8 | Google OR-Tools, VRP solver |
| **scipy** | ≥1.11 | Spatial computations, distance matrices |
| **plotly** | ≥5.18 | Interaktywne wykresy, mapy |
| **streamlit** | ≥1.30 | Web UI framework |
| **scikit-learn** | ≥1.3 | (Opcjonalnie) K-Means clustering |

**Biblioteki pomocnicze:**

* `python-dotenv`: Konfiguracja (credentials)  
* `loguru`: Logowanie  
* `pydantic`: Walidacja danych  
* `fpdf2` lub `reportlab`: Generowanie PDF  
* `openpyxl`: Export do Excel

### **9.2 Struktura Plików Projektu**

liewood\_wave\_optimizer/  
│  
├── config/  
│   ├── \_\_init\_\_.py  
│   ├── settings.py              \# Konfiguracja globalna (czyta .env)  
│   ├── database.py              \# Klasa OracleConnection  
│   └── parameters.py            \# Parametry algorytmów (max\_volume, etc.)  
│  
├── data/  
│   ├── \_\_init\_\_.py  
│   ├── loaders.py               \# OracleDataLoader class  
│   ├── preprocessors.py         \# ShipmentPreprocessor, data cleaning  
│   ├── validators.py            \# Walidacja danych, constraints  
│   └── converters.py            \# LocationConverter class  
│  
├── optimization/  
│   ├── \_\_init\_\_.py  
│   ├── base.py                  \# Abstract base classes  
│   ├── basic\_algorithm.py       \# Algorytm Michała (last aisle heuristic)  
│   ├── distance\_matrix.py       \# Funkcje do budowy macierzy odległości  
│   ├── tsp\_solver.py            \# Solver TSP dla pojedynczej wysyłki  
│   ├── ortools\_vrp.py           \# OR-Tools VRP solver  
│   ├── policy1\_solver.py        \# POLITYKA 1: separate waves  
│   ├── policy2\_solver.py        \# POLITYKA 2: consolidated waves  
│   └── metrics.py               \# Obliczanie KPI, porównania  
│  
├── visualization/  
│   ├── \_\_init\_\_.py  
│   ├── warehouse\_map.py         \# plot\_warehouse\_map()  
│   ├── route\_viz.py             \# plot\_route(), animate\_route()  
│   ├── comparison\_charts.py     \# plot\_comparison(), histograms, etc.  
│   └── themes.py                \# Plotly themes, color palettes  
│  
├── integration/  
│   ├── \_\_init\_\_.py  
│   ├── oracle\_writer.py         \# Zapis do tabel pośrednich  
│   ├── export\_csv.py            \# Export wyników do CSV  
│   ├── export\_json.py           \# Export do JSON  
│   └── report\_generator.py      \# Generowanie PDF reports  
│  
├── utils/  
│   ├── \_\_init\_\_.py  
│   ├── logging.py               \# Konfiguracja logowania  
│   └── helpers.py               \# Funkcje pomocnicze  
│  
├── tests/  
│   ├── \_\_init\_\_.py  
│   ├── test\_loaders.py  
│   ├── test\_converters.py  
│   ├── test\_algorithms.py  
│   └── test\_integration.py  
│  
├── streamlit\_app.py             \# Główna aplikacja Streamlit  
├── requirements.txt             \# Zależności  
├── .env.example                 \# Przykładowa konfiguracja  
├── .gitignore  
├── README.md  
└── LICENSE

### **9.3 Konfiguracja (`.env`)**

\# Oracle Database  
ORACLE\_USER=logwin\_user  
ORACLE\_PASSWORD=secret\_password  
ORACLE\_DSN=hostname:1521/service\_name

\# Algorithm Parameters  
MAX\_VOLUME\_CART\_L=1000  
MAX\_SHIPMENTS\_B2C=20  
MAX\_SHIPMENTS\_B2B=6  
DEFAULT\_OWNER=LIE

\# OR-Tools Parameters  
ORTOOLS\_TIME\_LIMIT\_SECONDS=30  
ORTOOLS\_SOLUTION\_LIMIT=100

\# Visualization  
PLOTLY\_THEME=plotly\_white  
MAP\_DEFAULT\_HEIGHT=800

\# Logging  
LOG\_LEVEL=INFO  
LOG\_FILE=logs/optimizer.log

### **9.4 Zależności (`requirements.txt`)**

\# Core  
python\>=3.10

\# Data manipulation  
pandas\>=2.0.0  
numpy\>=1.24.0

\# Database  
oracledb\>=2.0.0

\# Optimization  
ortools\>=9.8.0  
scipy\>=1.11.0

\# Visualization  
plotly\>=5.18.0  
streamlit\>=1.30.0

\# Optional ML  
scikit-learn\>=1.3.0

\# Utilities  
python-dotenv\>=1.0.0  
loguru\>=0.7.0  
pydantic\>=2.5.0

\# Export  
fpdf2\>=2.7.0  
openpyxl\>=3.1.0

\# Testing  
pytest\>=7.4.0  
pytest-cov\>=4.1.0

---

## **10\. Metryki i KPI**

### **10.1 Główny KPI**

**Suma metrów pokonanych przez wszystkich pikerów**

Formuła:

Total\_Distance \= Σ(i=1 to N\_waves) Distance(Wave\_i)

gdzie:  
Distance(Wave\_i) \= Σ(j=1 to M\_locations\_in\_wave) distance(loc\_j, loc\_j+1)  
\+ distance(start, first\_location)   
\+ distance(last\_location, start)

**Cel:** Minimalizacja

### **10.2 Metryki Pomocnicze**

#### **Metryki efektywności operacyjnej**

| Metryka | Formuła | Jednostka | Cel |
| ----- | ----- | ----- | ----- |
| Liczba fal | N | sztuki | Minimalizacja |
| Średni dystans/fala | Total\_Distance / N | m | Minimalizacja |
| Mediana dystansu/fala | median(distances) | m | Minimalizacja |
| Odchylenie std dystansu | std(distances) | m | Minimalizacja (równomierność) |
| Max dystans fali | max(distances) | m | Minimalizacja |

#### **Metryki wykorzystania zasobów**

| Metryka | Formuła | Jednostka | Cel |
| ----- | ----- | ----- | ----- |
| Wykorzystanie objętości | (Σ volume\_used) / (N × 1000L) | % | Maksymalizacja |
| Średnia wysyłek/fala | (Σ shipments) / N | sztuki | Optymalizacja |
| Pustych miejsc/fala | max\_shipments \- avg\_shipments | sztuki | Minimalizacja |

#### **Metryki pokrycia magazynu**

| Metryka | Formuła | Jednostka | Cel |
| ----- | ----- | ----- | ----- |
| Unikalne alejki odwiedzone | count(unique(aisles)) | sztuki | Informacyjne |
| Średnia alejek/fala | (Σ aisles\_per\_wave) / N | sztuki | Minimalizacja |
| Overlap alejek między falami | % | % | Informacyjne |

#### **Metryki wydajności algorytmu**

| Metryka | Formuła | Jednostka | Cel |
| ----- | ----- | ----- | ----- |
| Czas obliczeń | execution\_time | sekundy | Minimalizacja |
| Pamięć użyta | memory\_peak | MB | Minimalizacja |
| Iteracje do konwergencji | iterations | sztuki | Informacyjne |

### **10.3 Metryki Porównawcze (POLITYKA 1 vs 2\)**

| Metryka | Formuła | Jednostka |
| ----- | ----- | ----- |
| Redukcja metrów | (Dist\_P1 \- Dist\_P2) / Dist\_P1 × 100% | % |
| Redukcja fal | (N\_P1 \- N\_P2) / N\_P1 × 100% | % |
| Poprawa wykorzystania | Util\_P2 \- Util\_P1 | p.p. |
| Stosunek wydajności | Dist\_P1 / Dist\_P2 | ratio |

**Testy statystyczne:**

* T-test dla różnicy średnich dystansów fal  
* Mann-Whitney U test (nieparametryczny)  
* Wilcoxon signed-rank test (sparowane próbki)  
* p-value \< 0.05 \= różnica istotna statystycznie

### **10.4 Dashboard KPI (Przykład)**

╔════════════════════════════════════════════════════════════════╗  
║                   PORÓWNANIE POLITYK                            ║  
╠════════════════════════════════════════════════════════════════╣  
║                                                                 ║  
║  📊 KPI GŁÓWNE                                                  ║  
║  ┌──────────────────────────────────────────────────────────┐ ║  
║  │              POLITYKA 1    │    POLITYKA 2    │   DELTA   │ ║  
║  ├──────────────────────────────────────────────────────────┤ ║  
║  │ Suma metrów      4,250 m   │     3,180 m      │  \-25.2% ✓ │ ║  
║  │ Liczba fal          15     │        12        │  \-20.0% ✓ │ ║  
║  │ Śr. dystans/fala  283 m    │      265 m       │   \-6.4% ✓ │ ║  
║  └──────────────────────────────────────────────────────────┘ ║  
║                                                                 ║  
║  🎯 WYKORZYSTANIE ZASOBÓW                                       ║  
║  ┌──────────────────────────────────────────────────────────┐ ║  
║  │ Objętość           72%     │       89%        │  \+17 p.p. │ ║  
║  │ Śr. wysyłek/fala   12.3    │       15.4       │   \+25%    │ ║  
║  └──────────────────────────────────────────────────────────┘ ║  
║                                                                 ║  
║  ⏱️  WYDAJNOŚĆ                                                  ║  
║  ┌──────────────────────────────────────────────────────────┐ ║  
║  │ Czas obliczeń     2.1 s    │      7.3 s       │  \+247%    │ ║  
║  └──────────────────────────────────────────────────────────┘ ║  
║                                                                 ║  
║  📈 TEST STATYSTYCZNY                                           ║  
║  ┌──────────────────────────────────────────────────────────┐ ║  
║  │ T-test: t=-3.42, p=0.003 → Różnica istotna statystycznie  │ ║  
║  │ Confidence interval: \[-420m, \-150m\] dla różnicy średnich  │ ║  
║  └──────────────────────────────────────────────────────────┘ ║  
║                                                                 ║  
║  ✅ REKOMENDACJA: POLITYKA 2                                   ║  
║     Oszczędność: 1,070 m/dzień × 250 dni/rok \= 267.5 km/rok   ║  
║     ROI: \~6-8 miesięcy (wymaga adaptacji WMS)                 ║  
╚════════════════════════════════════════════════════════════════╝

---

## **11\. Przypadki Użycia (Use Cases)**

### **11.1 Use Case 1: Codzienna Optymalizacja Fal**

**Aktorzy:** Lider zmiany, System

**Trigger:** Początek dnia roboczego (6:00)

**Pre-conditions:**

* Zamówienia na dzień już w systemie (status 'ED')  
* Stock zaktualizowany  
* Aplikacja uruchomiona

**Scenariusz główny:**

1. Lider otwiera aplikację  
2. System automatycznie proponuje zakres dat \= dziś  
3. System pokazuje podsumowanie zamówień  
4. Lider klika "Uruchom Optymalizację" (POLITYKA 2, OR-Tools, Auto wózki)  
5. System oblicza optymalne fale (\~10 sekund)  
6. Lider przegląda wyniki w UI  
7. Lider klika "Zapisz do Oracle"  
8. System zapisuje fale do tabel pośrednich (status 'OK')  
9. Job w Qguar automatycznie pobiera fale (co 5 min)  
10. Qguar tworzy zlecenia transportowe  
11. Pikerzy widzą zlecenia na skanerach i rozpoczynają pracę

**Post-conditions:**

* Fale utworzone w Qguar  
* Zlecenia transportowe aktywne  
* Dystans zminimalizowany

**Alternatywne scenariusze:**

* **3a.** Brak zamówień na dzień → System informuje, kończy  
* **9a.** Qguar zwraca błąd (np. wysyłka już w innej fali) → Status 'ER', log z błędem, lider poprawia ręcznie

### **11.2 Use Case 2: Porównanie Polityk (Analiza)**

**Aktorzy:** Manager operacyjny, Analityk

**Trigger:** Potrzeba decyzji o wdrożeniu POLITYKI 2

**Pre-conditions:**

* Historyczne dane za ostatni miesiąc dostępne

**Scenariusz główny:**

1. Analityk otwiera aplikację  
2. Wybiera zakres dat \= ostatni miesiąc  
3. Wybiera "Porównaj Polityki"  
4. System uruchamia optymalizację dla obu polityk na tym samym zestawie danych  
5. System generuje porównanie (może trwać kilka minut dla dużego zakresu)  
6. Analityk przegląda wykresy, metryki, testy statystyczne  
7. Analityk klika "Eksportuj Raport (PDF)"  
8. System generuje PDF z:  
   * Executive summary  
   * Wykresy porównawcze  
   * Statystyki  
   * Rekomendacja  
9. Analityk wysyła raport do managera  
10. Manager podejmuje decyzję na podstawie danych

**Post-conditions:**

* Raport PDF zapisany  
* Dane dostępne do dalszej analizy  
* Decyzja biznesowa poparta danymi

### **11.3 Use Case 3: Symulacja "Co Jeśli"**

**Aktorzy:** Planer, System

**Trigger:** Pytanie: "Co się stanie jeśli będziemy mieli tylko 10 wózków zamiast 15?"

**Scenariusz główny:**

1. Planer otwiera zakładkę "Symulacja Liczby Wózków"  
2. Wybiera zakres dat (np. najbliższy tydzień)  
3. System załadowuje dane  
4. Planer przesuwa slider: 1 → 20 wózków  
5. Dla każdej wartości system:  
   * Uruchamia optymalizację z ograniczeniem N wózków  
   * Oblicza metryki  
   * Aktualizuje wykresy w real-time  
6. Planer obserwuje:  
   * Krzywa dystans vs liczba wózków  
   * Punkt przegięcia (diminishing returns)  
   * Trade-off koszt vs efektywność  
7. Planer identyfikuje optymalną liczbę wózków \= 12  
8. Planer zapisuje notatkę / screenshot wyników

**Post-conditions:**

* Optymalna liczba wózków ustalona  
* Uzasadnienie decyzji biznesowej

### **11.4 Use Case 4: Debugowanie Problematycznej Fali**

**Aktorzy:** Support IT, Lider zmiany

**Trigger:** Piker zgłasza, że trasa w fali jest nielogiczna (za długa)

**Scenariusz główny:**

1. Support otwiera aplikację  
2. W panelu wpisuje numer fali (np. z raportu pikera)  
3. System ładuje dane historyczne fali z Oracle  
4. Support przechodzi do "Wizualizacja Tras"  
5. Wybiera problematyczną falę z listy  
6. System pokazuje trasę na mapie  
7. Support identyfikuje problem:  
   * Lokalizacja "WW1-15-A-042" jest po drugiej stronie magazynu  
   * Wydaje się być błędnie zmapowana  
8. Support sprawdza w "Mapa Magazynu" gdzie ta lokalizacja faktycznie jest  
9. Support znajduje bug w konwersji lokalizacji (złe CARDINAL\_NR)  
10. Support poprawia w kodzie / zgłasza do dewelopera  
11. Support pon

ownie generuje falę po poprawce 12\. Support porównuje: \- Stara trasa: 387 m \- Nowa trasa: 298 m (-23%) 13\. Support informuje lidera o rozwiązaniu 14\. System loguje incident do dalszej analizy

**Post-conditions:**

* Bug zidentyfikowany i naprawiony  
* Dokumentacja zaktualizowana  
* Fala zregenerowana poprawnie

### **11.5 Use Case 5: Planowanie Tygodniowe (Batch)**

**Aktorzy:** Planer główny, System

**Trigger:** Piątek, planowanie na cały następny tydzień

**Pre-conditions:**

* Prognozy zamówień na tydzień dostępne  
* Harmonogram dostępności pikerów znany

**Scenariusz główny:**

1. Planer otwiera aplikację  
2. Wybiera zakres dat \= cały następny tydzień (poniedziałek-piątek)  
3. System załadowuje wszystkie zamówienia (\~1200 wysyłek)  
4. Planer wybiera:  
   * POLITYKA 2 (konsolidacja)  
   * OR-Tools VRP  
   * Liczba wózków: Auto (z limitem dziennym \= 15\)  
5. Planer klika "Uruchom Optymalizację Batch"

System procesuje dzień po dniu:  
 Poniedziałek: 247 wysyłek → 12 fal, 3,180 mWtorek:       189 wysyłek → 9 fal, 2,450 mŚroda:        312 wysyłek → 15 fal, 4,120 mCzwartek:     201 wysyłek → 10 fal, 2,780 mPiątek:       251 wysyłek → 13 fal, 3,290 mRAZEM: 59 fal, 15,820 m

6.   
7. System pokazuje tabelę podsumowania na tydzień  
8. Planer eksportuje:  
   * CSV z przypisaniem wysyłek do fal (per dzień)  
   * PDF z harmonogramem tygodniowym  
9. Planer NIE zapisuje jeszcze do Oracle (za wcześnie)  
10. W niedzielę wieczorem planer:  
    * Odświeża dane (zamówienia mogły się zmienić)  
    * Regeneruje fale na poniedziałek  
    * Zapisuje do Oracle tylko na poniedziałek

**Post-conditions:**

* Tygodniowy plan operacyjny gotowy  
* Harmonogram znany z wyprzedzeniem  
* Elastyczność na zmiany ostatniej chwili

---

## **12\. Scenariusze Testowe**

### **12.1 Test Jednostkowy: Konwersja Lokalizacji**

**Cel:** Weryfikacja poprawności mapowania lokalizacji WMS → (x, y)

**Dane wejściowe:**

test\_cases \= \[  
    {  
        'sp\_nr': 'WW1-01-A-001',  
        'sp\_class': 'LIE ZBIORKA PALETY',  
        'cardinal\_nr': 1,  
        'expected\_x': 0.0,      \# Pierwsza alejka  
        'expected\_y': 2.0       \# Offset \+ 0.5×module\_length  
    },  
    {  
        'sp\_nr': 'WW1-01-A-003',  
        'sp\_class': 'LIE ZBIORKA PALETY',  
        'cardinal\_nr': 3,  
        'expected\_x': 0.0,  
        'expected\_y': 2.0       \# Ten sam moduł co 001 i 002  
    },  
    {  
        'sp\_nr': 'WW1-12-A-068',  
        'sp\_class': 'LIE ZBIORKA REGALY KARTONOWE',  
        'cardinal\_nr': 68,  
        'expected\_x': 36.85,    \# (12-1) × 3.35  
        'expected\_y': \~33.6     \# Offset \+ (68//6)×2.8 \+ 1.4  
    }  
\]

**Kroki:**

1. Dla każdego test case:  
2. Wywołaj `convert_to_coordinates(sp_nr, sp_class, cardinal_nr)`  
3. Assert że zwrócone (x, y) ≈ expected (tolerancja ±0.1 m)

**Oczekiwany wynik:** Wszystkie testy PASS

### **12.2 Test Integracyjny: Pipeline End-to-End**

**Cel:** Weryfikacja całego przepływu od Oracle do wyników

**Pre-conditions:**

* Środowisko testowe QTEST3  
* Dane testowe w bazie (10 wysyłek przygotowanych)

**Scenariusz:**

1. Mock połączenia Oracle (lub użyj testowej bazy)  
2. Załaduj 10 testowych wysyłek  
3. Uruchom preprocessing  
4. Konwertuj lokalizacje  
5. Buduj macierz odległości  
6. Uruchom algorytm bazowy  
7. Sprawdź wyniki:  
   * Liczba fal \> 0  
   * Wszystkie wysyłki przypisane  
   * Ograniczenia objętości spełnione  
   * Suma dystansów \> 0  
8. Uruchom OR-Tools  
9. Porównaj wyniki (OR-Tools ≤ Bazowy w dystansie)

**Oczekiwany wynik:** Pipeline działa bez błędów, wyniki sensowne

### **12.3 Test Wydajnościowy: Duży Zestaw Danych**

**Cel:** Sprawdzenie jak system radzi sobie z rzeczywistym wolumenem

**Dane wejściowe:**

* 500 wysyłek (typowy tydzień)  
* 5000 unikalnych lokalizacji  
* Macierz odległości 5000×5000

**Metryki do zmierzenia:**

* Czas załadowania danych: \< 10 s  
* Czas konwersji lokalizacji: \< 5 s  
* Czas budowy macierzy odległości: \< 30 s  
* Czas optymalizacji (bazowa): \< 5 s  
* Czas optymalizacji (OR-Tools): \< 60 s  
* Użycie pamięci RAM: \< 4 GB

**Kroki:**

1. Przygotuj dane testowe (lub użyj produkcyjnych z PROD snapshot)  
2. Uruchom pipeline z timerem  
3. Monitoruj zużycie pamięci  
4. Zapisz wyniki

**Akceptacja:**

* Wszystkie operacje kończą się w określonych limitach czasowych  
* Brak memory leaks  
* System nie crashuje

### **12.4 Test Porównawczy: POLITYKA 1 vs 2**

**Cel:** Potwierdzenie, że POLITYKA 2 rzeczywiście daje lepsze wyniki

**Dane wejściowe:**

* 100 wysyłek (50 jednosztukowych \+ 50 wielosztukowych)  
* Rozkład alejek: równomierny

**Hipoteza:**

* POLITYKA 2 da ≤ liczbę fal niż POLITYKA 1  
* POLITYKA 2 da ≤ sumę metrów niż POLITYKA 1  
* Różnica powinna być istotna statystycznie

**Kroki:**

1. Uruchom optymalizację z POLITYKĄ 1  
2. Zapisz wyniki: N1 fal, D1 metrów  
3. Uruchom optymalizację z POLITYKĄ 2 na tych samych danych  
4. Zapisz wyniki: N2 fal, D2 metrów  
5. Oblicz: ΔN \= N1 \- N2, ΔD \= D1 \- D2  
6. Przeprowadź paired t-test na dystansach fal

**Oczekiwany wynik:**

* N2 ≤ N1 (POLITYKA 2 ma mniej lub równo fal)  
* D2 \< D1 (POLITYKA 2 ma mniej metrów)  
* p-value \< 0.05 (różnica istotna)

### **12.5 Test Walidacji: Ograniczenia Biznesowe**

**Cel:** Sprawdzenie czy solver respektuje wszystkie constrainty

**Dane wejściowe:**

* Wysyłka A: 900 L (prawie pełny wózek)  
* Wysyłka B: 200 L  
* Wysyłka C: 150 L  
* Limit: 1000 L

**Scenariusz:**

1. Uruchom optymalizację  
2. Sprawdź wyniki

**Oczekiwane zachowanie:**

* Wysyłka A w osobnej fali (900 L)  
* Wysyłki B \+ C w jednej fali (350 L \< 1000 L)  
* NIGDY: A \+ B (1100 L \> 1000 L ❌)

**Dodatkowe testy:**

* Max 20 wysyłek B2C → sprawdź że żadna fala B2C nie ma \>20  
* Max 6 wysyłek B2B → sprawdź że żadna fala B2B nie ma \>6  
* POLITYKA 1: jednosztukowe TYLKO w falach POZA SORTEREM

### **12.6 Test UI: Interaktywność Map**

**Cel:** Sprawdzenie czy wizualizacje działają poprawnie

**Scenariusz:**

1. Załaduj dane testowe (10 wysyłek)  
2. Otwórz "Mapa Magazynu"  
3. Sprawdź:  
   * Czy wszystkie kropki się renderują  
   * Hover pokazuje tooltip z danymi  
   * Click podświetla wysyłkę  
   * Zoom działa  
4. Otwórz "Wizualizacja Tras"  
5. Wybierz falę  
6. Sprawdź:  
   * Trasa się rysuje (linia)  
   * Numeracja kolejności widoczna  
   * Metryki się aktualizują

**Oczekiwany wynik:** UI responsywne, bez błędów JavaScript

---

## **13\. Strategia Wdrożenia**

### **13.1 Fazy Projektu**

**Faza 0: Przygotowanie (Tydzień 1-2)**

* Setup środowiska deweloperskiego  
* Połączenie z Oracle QTEST3  
* Analiza rzeczywistych danych (snapshot z PROD)  
* Walidacja założeń z zespołem operacyjnym

**Faza 1: MVP \- Algorytm Bazowy (Tydzień 3-4)**

* Implementacja zaciągania danych z Oracle  
* Preprocessing zamówień i stocku  
* Algorytm bazowy (last aisle heuristic)  
* Prosta wizualizacja (mapa \+ lista fal)  
* **Deliverable:** Działający prototyp z algorytmem Michała

**Faza 2: Konwersja Lokalizacji (Tydzień 5-6)**

* Implementacja LocationConverter  
* Budowa macierzy odległości  
* Walidacja konwersji na rzeczywistych danych  
* Unit testy  
* **Deliverable:** Poprawne mapowanie WMS → (x,y)

**Faza 3: OR-Tools VRP (Tydzień 7-9)**

* Implementacja VRP solver  
* Integracja z macierzą odległości  
* Tuning parametrów (time limits, strategies)  
* Testy wydajnościowe  
* **Deliverable:** Działający solver OR-Tools

**Faza 4: Polityki i Porównanie (Tydzień 10-11)**

* Implementacja POLITYKI 1 i 2  
* Moduł porównawczy  
* Wykresy i statystyki  
* Testy porównawcze  
* **Deliverable:** Funkcjonalność porównania polityk

**Faza 5: UI Streamlit (Tydzień 12-14)**

* Design interfejsu  
* Implementacja wszystkich stron  
* Interaktywne wizualizacje (Plotly)  
* Animacje tras  
* **Deliverable:** Pełnofunkcjonalny UI

**Faza 6: Integracja Oracle (Tydzień 15-16)**

* Implementacja oracle\_writer  
* Zapis do tabel pośrednich  
* Obsługa statusów i błędów  
* Testy integracyjne z Qguar (QTEST3)  
* **Deliverable:** Pełna integracja z WMS

**Faza 7: Eksporty i Raporty (Tydzień 17\)**

* Eksport CSV, JSON  
* Generator PDF raportów  
* Email notifications (opcjonalnie)  
* **Deliverable:** Funkcjonalności eksportu

**Faza 8: Testy UAT (Tydzień 18-19)**

* User Acceptance Testing z liderami zmian  
* Zbieranie feedbacku  
* Poprawki i ulepszenia  
* Dokumentacja użytkownika  
* **Deliverable:** Aplikacja gotowa do pilotu

**Faza 9: Pilot (Tydzień 20-24)**

* Wdrożenie na QTEST3 dla wybranej grupy użytkowników  
* Monitoring wyników (real-time)  
* Porównanie z planowaniem ręcznym  
* Analiza ROI  
* **Deliverable:** Raport z pilotu, rekomendacje

**Faza 10: Produkcja (Tydzień 25+)**

* Migracja na PROD  
* Szkolenia dla wszystkich użytkowników  
* Monitoring i wsparcie  
* Continuous improvement

### **13.2 Kryteria Sukcesu**

**Minimum Viable Product (MVP):**

* ✅ System potrafi zaciągnąć dane z Oracle  
* ✅ System tworzy fale spełniające ograniczenia biznesowe  
* ✅ Wyniki zapisują się do tabel pośrednich  
* ✅ Qguar potrafi pobrać i przetworzyć fale

**Sukces Pilotu:**

* ✅ Redukcja metrów o minimum 15% vs planowanie ręczne  
* ✅ Redukcja liczby fal o minimum 10%  
* ✅ Czas obliczeń \< 60s dla dziennego zestawu zamówień  
* ✅ 90% fal procesowanych bez błędów w Qguar  
* ✅ Pozytywny feedback od minimum 80% użytkowników

**Sukces Wdrożenia Produkcyjnego:**

* ✅ POLITYKA 2 wdrożona i aktywna  
* ✅ Redukcja metrów utrzymana przez 3 miesiące  
* ✅ ROI osiągnięty w ciągu 8 miesięcy  
* ✅ System używany codziennie przez 100% liderów  
* ✅ Zero krytycznych bugów przez 1 miesiąc

### **13.3 Ryzyka i Mitygacja**

| Ryzyko | Prawdopodobieństwo | Wpływ | Mitygacja |
| ----- | ----- | ----- | ----- |
| Konwersja lokalizacji niepoprawna | Średnie | Wysoki | Szczegółowa walidacja z zespołem magazynu, testy z rzeczywistymi danymi |
| OR-Tools za wolny dla dużych zestawów | Średnie | Średni | Limity czasowe, fallback do algorytmu bazowego |
| Qguar nie akceptuje niektórych fal | Wysokie | Wysoki | Szczegółowa walidacja przed zapisem, logi błędów, mechanizm retry |
| Zmiana procesów magazynowych opóźniona | Średnie | Średni | Rozpoczęcie od POLITYKI 1 (status quo) |
| Opór użytkowników przed zmianą | Niskie | Średni | Szkolenia, pokazanie oszczędności, włączenie w projekt |
| Integracja z WMS problematyczna | Niskie | Wysoki | Wczesne testy integracyjne, wsparcie Quantum Software |

---

## **14\. Maintenance i Rozwój**

### **14.1 Monitoring Produkcyjny**

**Metryki do śledzenia codziennie:**

* Liczba fal wygenerowanych  
* Suma metrów (trend tygodniowy)  
* Średnie wykorzystanie wózków  
* Czas obliczeń algorytmu  
* Liczba błędów w Qguar (status 'ER')  
* Liczba ręcznych interwencji

**Dashboard Ops (Streamlit Admin Panel):**

* Real-time status last 24h  
* Alert system (email/Slack) przy anomaliach  
* Log viewer dla błędów  
* Health check connection Oracle

### **14.2 Rozwój Przyszłościowy (Roadmap)**

**Q1 2026: Zaawansowana Optymalizacja**

* Implementacja Genetic Algorithm  
* K-Means clustering dla stref magazynu  
* Multi-objective optimization (metry \+ czas)  
* Machine Learning do predykcji czasów zbierania

**Q2 2026: Rozszerzenie Funkcjonalności**

* Planowanie dla fal SOP  
* Obsługa magazynu FQ (Fashion & Quick Move)  
* Integracja z systemem WMS (bezpośrednie API zamiast tabel)  
* Mobile app dla pikerów (podgląd trasy na żywo)

**Q3 2026: Analityka Zaawansowana**

* Analiza produktywności pikerów (per osoba)  
* Predykcja wolumenu zamówień (forecasting)  
* Optymalizacja rozmieszczenia stocku (ABC analysis)  
* What-if scenarios (symulacja zmian layoutu magazynu)

**Q4 2026: Automatyzacja**

* Fully automated wave planning (cron job)  
* Dynamic re-optimization (real-time adjustments)  
* Integration with AGVs/robotics (jeśli wdrożone)  
* AI-powered decision support

---

## **15\. Dokumentacja dla Developera**

### **15.1 Checklist Przed Rozpoczęciem Kodowania**

**Środowisko:**

* \[ \] Python 3.10+ zainstalowany  
* \[ \] Virtualenv utworzony  
* \[ \] `requirements.txt` zainstalowany (`pip install -r requirements.txt`)  
* \[ \] `.env` skonfigurowany z credentials Oracle  
* \[ \] Połączenie z Oracle QTEST3 przetestowane  
* \[ \] Git repository utworzony

**Dane:**

* \[ \] Snapshot danych z PROD pobrany (lub dostęp do QTEST3)  
* \[ \] Przykładowe dane testowe przygotowane (10-20 wysyłek)  
* \[ \] Item\_master zaciągnięty do lokalnego CSV  
* \[ \] Mapa lokalizacji (miejsca zbiórki) zaciągnięta

**Zrozumienie biznesowe:**

* \[ \] Specyfikacja przeczytana w całości  
* \[ \] Pytania do zespołu Logwin wyjaśnione  
* \[ \] Wizyta w magazynie (opcjonalnie, ale zalecana)  
* \[ \] Zrozumienie różnicy między falami SWC i POZA SORTEREM

### **15.2 Kolejność Implementacji (Sugerowana)**

**Sprint 1: Foundation**

1. Setup projektu (struktura folderów)  
2. `config/database.py` \- klasa OracleConnection  
3. `data/loaders.py` \- fetch\_shipments(), fetch\_stock()  
4. Testy jednostkowe dla loaderów  
5. Zapisanie przykładowych danych do CSV (dla szybszego testowania)

**Sprint 2: Data Preprocessing**

1. `data/preprocessors.py` \- ShipmentPreprocessor  
2. Agregacja wysyłek (objętość, waga, lokalizacje)  
3. `data/validators.py` \- walidacja ograniczeń  
4. Testy dla preprocessingu

**Sprint 3: Location Conversion**

1. `data/converters.py` \- LocationConverter class  
2. `convert_to_coordinates()` \- kluczowa funkcja  
3. `build_distance_matrix()` \- macierz Manhattan  
4. Wizualizacja lokalizacji (scatter plot) dla debugowania  
5. Testy jednostkowe (wszystkie test cases z sekcji 12.1)

**Sprint 4: Algorytm Bazowy**

1. `optimization/basic_algorithm.py`  
2. Sortowanie po max\_aisle  
3. Greedy grouping z ograniczeniami  
4. Testy z przykładowymi danymi

**Sprint 5: OR-Tools VRP**

1. `optimization/ortools_vrp.py`  
2. Setup RoutingModel  
3. Distance callback  
4. Capacity dimensions  
5. Solve() i extraction solution  
6. Testy wydajnościowe

**Sprint 6: Polityki**

1. `optimization/policy1_solver.py` \- rozdzielne fale  
2. `optimization/policy2_solver.py` \- konsolidacja  
3. `optimization/metrics.py` \- obliczanie KPI  
4. Testy porównawcze

**Sprint 7: Wizualizacja**

1. `visualization/warehouse_map.py` \- mapa Plotly  
2. `visualization/route_viz.py` \- trasy  
3. `visualization/comparison_charts.py` \- wykresy  
4. Testy interaktywności

**Sprint 8: Streamlit UI**

1. `streamlit_app.py` \- struktura stron  
2. Panel Kontrolny (inputs)  
3. Strona Mapa  
4. Strona Trasy  
5. Strona Porównanie  
6. Polish UI/UX

**Sprint 9: Integracja Oracle**

1. `integration/oracle_writer.py` \- zapis do tabel  
2. Obsługa statusów (CR/OK/CF/ER)  
3. Mechanizm retry przy błędach  
4. Testy integracyjne z QTEST3

**Sprint 10: Eksporty**

1. `integration/export_csv.py`  
2. `integration/export_json.py`  
3. `integration/report_generator.py` (PDF)  
4. Szablony raportów

### **15.3 Debugging Tips**

**Problem: Konwersja lokalizacji daje dziwne współrzędne**

* Sprawdź `cardinal_nr` \- czy jest sensowny?  
* Sprawdź `sp_class` \- czy dobrze mapujesz `PLACES_PER_MODULE`?  
* Wizualizuj: narysuj scatter plot wszystkich lokalizacji  
* Porównaj z rzeczywistym layoutem magazynu (zdjęcie/plan)

**Problem: OR-Tools nie znajduje rozwiązania**

* Zwiększ `time_limit_seconds`  
* Zmień `first_solution_strategy` (np. PATH\_CHEAPEST\_ARC → SAVINGS)  
* Sprawdź czy ograniczenia nie są za restrykcyjne  
* Zmniejsz zestaw danych (test na 10 wysyłkach)  
* Dodaj logi: `routing.solver().WallTime()`

**Problem: Fale nie spełniają ograniczeń objętości**

* Sprawdź `calculate_shipment_volume()` \- czy poprawnie?  
* Sprawdź czy `item_master` ma poprawne VOLUME\_L  
* Dodaj asserty w kodzie przed utworzeniem fali  
* Log każdej fali: suma objętości vs limit

**Problem: Qguar zwraca błędy przy imporcie fal**

* Sprawdź logi w kolumnie LOG tabel pośrednich  
* Najczęstsze przyczyny:  
  * Wysyłka już w innej fali  
  * Błędny status wysyłki (nie 'ED')  
  * Niewłaściwy właściciel (FIRM\_NR)  
* Dodaj pre-validation przed zapisem do Oracle  
* Testuj na pojedynczej fali najpierw

---

## **16\. Glosariusz**

| Termin | Definicja |
| ----- | ----- |
| **Fala** | Grupa zamówień planowanych do jednoczesnej kompletacji przez jednego pikera na jednym wózku |
| **Wózek pikerski** | Mobilna jednostka transportowa o pojemności 1 m³, używana przez pikera do zbierania produktów |
| **Piker** | Pracownik magazynu wykonujący kompletację (zbieranie produktów z lokalizacji) |
| **Kompletacja / Picking** | Proces zbierania produktów z miejsc magazynowych zgodnie ze zleceniem |
| **Alejka** | Przestrzeń między dwoma regałami, numerowana 1-17 |
| **Moduł** | Sekcja regału o długości 2,8 m, zawierająca 3 lub 6 pozycji w zależności od typu |
| **Lokalizacja / Miejsce** | Konkretna pozycja w magazynie, identyfikowana kodem (np. WW1-12-A-068) |
| **SWC** | Sorter With Consolidation \- fala wielosztukowa z użyciem sortera |
| **POZA SORTEREM** | Fala jednosztukowa omijająca sorter, trafiająca bezpośrednio do pakowania |
| **SOP** | Special Order Processing \- fala dla dużych zamówień paletowych |
| **Wysyłka / Shipment** | Pojedyncze zamówienie klienta do wysłania |
| **Zlecenie wydania / Order** | Dokument w WMS na podstawie którego tworzona jest wysyłka |
| **UZ** | Zlecenie transportowe (z niem. "Umlagerungsauftrag") \- polecenie przeniesienia towaru |
| **CARDINAL\_NR** | Globalny numer porządkowy lokalizacji w systemie WMS |
| **SP\_NR** | Storage Place Number \- kod lokalizacji (np. WW1-12-A-068) |
| **SP\_CLASS** | Storage Place Class \- klasa miejsca (paletowe/kartonowe/etc.) |
| **ITEM\_MASTER** | Tabela główna produktów z wymiarami i wagą |
| **B2C** | Business-to-Consumer \- zamówienia do klientów końcowych |
| **B2B** | Business-to-Business \- zamówienia do firm/sklepów |
| **VRP** | Vehicle Routing Problem \- problem optymalizacyjny trasowania pojazdów |
| **TSP** | Travelling Salesman Problem \- problem komiwojażera |
| **Manhattan distance** | Metryka odległości prostokątnej (suma |
| **OR-Tools** | Biblioteka Google do optymalizacji kombinatorycznej |
| **Macierz odległości** | Tablica n×n zawierająca odległości między wszystkimi parami lokalizacji |
| **KPI** | Key Performance Indicator \- kluczowy wskaźnik efektywności |
| **POLITYKA 1** | Status quo \- rozdzielne fale dla jedno- i wielosztukowych |
| **POLITYKA 2** | Konsolidacja \- mieszanie typów w jednej fali SWC |
| **Qguar / Quantum** | System WMS (Warehouse Management System) używany w magazynie |
| **IFC\_L4S** | Schemat Oracle dla interfejsu Logwin ↔ Qguar |
| **Tabele pośrednie** | SH\_SHIP\_WAVES, SH\_SHIP\_WAVE\_ITEMS \- do komunikacji między systemami |

---

## **17\. Kontakty i Zasoby**

### **17.1 Zespół Projektowy**

**Strona Logwin:**

* Michał Dombek \- Kierownik Linii Pakującej, pomysłodawca algorytmu bazowego  
* Grzegorz Sosnowski \- Zatwierdzający zakres  
* Arkadiusz Sobczyk \- Senior LAS Specialist, właściciel RFC

**Strona Quantum (Qguar WMS):**

* Paulina Rówińska \- Programista, wyceny i implementacja po stronie WMS  
* Bartłomiej Druzgała \- Developer

**Magazyn (Operacje):**

* Liderzy zmian \- użytkownicy końcowi systemu  
* Pikerzy \- feedbacko wydajności tras

### **17.2 Zasoby Techniczne**

**Dokumentacja:**

* Qguar WMS: https://qsupport.quantum-software.com  
* OR-Tools: https://developers.google.com/optimization  
* Plotly: https://plotly.com/python/  
* Streamlit: https://docs.streamlit.io

**Repozytoria:**

* Redmine GLPI 20749: https://qsupport.quantum-software.com/issues/20749  
* RFC 99979: https://qsupport.quantum-software.com/issues/99979  
* RFC 103080: https://qsupport.quantum-software.com/issues/103080

**Bazy Danych:**

* PROD: hostname:1521/prod\_service  
* QTEST3: hostname:1521/qtest3\_service

---

## **18\. Zakończenie Specyfikacji**

### **18.1 Podsumowanie**

Niniejsza specyfikacja definiuje kompletny system optymalizacji fal kompletacji dla magazynu Liewood, obejmujący:

✅ **Cel biznesowy:** Minimalizacja metrów pokonanych przez pikerów  
 ✅ **Główny KPI:** Suma dystansów wszystkich tras pikingowych  
 ✅ **Dwa scenariusze:** POLITYKA 1 (status quo) vs POLITYKA 2 (konsolidacja)  
 ✅ **Technologia:** Python \+ OR-Tools \+ Plotly/Streamlit \+ Oracle  
 ✅ **Algorytmy:** Bazowy (Michał) \+ Macierz odległości \+ OR-Tools VRP  
 ✅ **Wizualizacja:** Mapa magazynu, trasy, porównania, symulacje  
 ✅ **Integracja:** Pełna integracja z Qguar WMS poprzez tabele pośrednie  
 ✅ **Wdrożenie:** Plan 10-fazowy, pilot, produkcja

### **18.2 Sukces Projektu**

Projekt zostanie uznany za sukces, gdy:

* System codziennie używany przez liderów zmian  
* Redukcja metrów o minimum 20% vs planowanie ręczne  
* POLITYKA 2 wdrożona i przynosząca oszczędności  
* ROI osiągnięty w ciągu 8 miesięcy  
* Pozytywny feedback od użytkowników

### **18.3 Następne Kroki**

1. **Akceptacja specyfikacji** przez wszystkie

strony (Logwin, Quantum, Management) 2\. **Kickoff meeting** \- omówienie szczegółów, Q\&A, ustalenie harmonogramu 3\. **Setup środowiska** \- dostępy, narzędzia, repozytoria 4\. **Start development** \- Sprint 1 zgodnie z planem z sekcji 15.2 5\. **Weekly sync meetings** \- postęp, blockers, decyzje 6\. **Demo sessions** \- prezentacja działających funkcjonalności co 2 tygodnie 7\. **UAT preparation** \- scenariusze testowe, dane testowe, użytkownicy pilotażowi 8\. **Go-live decision** \- na podstawie wyników pilotu

### **18.4 Pytania Otwarte (Do Wyjaśnienia Przed Startem)**

**Pytania operacyjne:**

1. ❓ Jaka jest **dokładna waga maksymalna** wózka pikerskiego? (założono \~500 kg)  
2. ❓ Czy istnieje **dokumentacja layoutu** magazynu z dokładnymi wymiarami?  
3. ❓ Ile **czasu średnio** zajmuje zbieranie jednego produktu? (dla szacowania czasów tras)  
4. ❓ Czy są **preferencje alejek** (np. gorące strefy dla fast-movers)?  
5. ❓ Jaka jest **średnia prędkość** pikera w magazynie? (dla animacji i szacowania)

**Pytania techniczne:**

1. ❓ Czy mamy dostęp do **historycznych danych** z produkcji? (3-6 miesięcy)  
2. ❓ Jak często **aktualizowane są lokalizacje** stocku? (real-time vs batch?)  
3. ❓ Czy system Qguar ma **API** czy tylko tabele pośrednie?  
4. ❓ Kto będzie **maintainerem** systemu po wdrożeniu?  
5. ❓ Jaki jest **backup plan** jeśli algorytm zawiedzie? (fallback do ręcznego?)

**Pytania biznesowe:**

1. ❓ Jaki jest **budżet** na ewentualne licencje (Gurobi, komercyjne solvery)?  
2. ❓ Czy planowane są **inwestycje w infrastrukturę** magazynu (AGV, robotyka)?  
3. ❓ Jakie są **plany rozwoju** wolumenu zamówień (forecasting)?  
4. ❓ Czy rozważane jest **rozszerzenie** na inne magazyny Logwin?  
5. ❓ Jaki jest **docelowy ROI** i w jakim czasie?

---

## **19\. Appendix: Przykładowe Dane**

### **19.1 Przykładowa Struktura Danych Wejściowych**

**Shipments DataFrame (po preprocessingu):**

shipment\_id | order\_kind | channel | total\_volume\_l | total\_weight\_kg | locations\_list              | max\_aisle  
\------------|------------|---------|----------------|-----------------|-----------------------------|-----------  
830079      | S          | B2C     | 12.5           | 2.3             | \['WW1-03-A-015'\]            | 3  
830061      | M          | B2C     | 45.8           | 8.1             | \['WW1-05-A-032', 'WW1-07-...| 7  
830060      | M          | B2B     | 187.3          | 28.5            | \['WW1-01-A-003', 'WW1-02-...| 11  
830042      | S          | B2C     | 8.2            | 1.5             | \['WW1-12-A-068'\]            | 12  
...

**Stock with Locations DataFrame:**

product\_nr | sp\_nr         | sp\_class                      | cardinal\_nr | aisle\_nr | available\_qty | x      | y  
\-----------|---------------|-------------------------------|-------------|----------|---------------|--------|-------  
LW-12345   | WW1-03-A-015  | LIE ZBIORKA PALETY            | 15          | 3        | 45            | 6.70   | 15.60  
LW-67890   | WW1-05-A-032  | LIE ZBIORKA REGALY KARTONOWE  | 98          | 5        | 120           | 13.40  | 47.20  
LW-11111   | WW1-07-A-051  | LIE ZBIORKA POLOWKOWE         | 203         | 7        | 22            | 20.10  | 72.40  
...

**Distance Matrix (fragment 5×5):**

            WW1-03-A-015  WW1-05-A-032  WW1-07-A-051  WW1-12-A-068  WW1-01-A-003  
WW1-03-A-015    0.00         38.45         67.20         104.15        8.30  
WW1-05-A-032   38.45          0.00         28.75          65.70       46.75  
WW1-07-A-051   67.20         28.75          0.00          36.95       75.50  
WW1-12-A-068  104.15         65.70         36.95           0.00      112.45  
WW1-01-A-003    8.30         46.75         75.50         112.45        0.00

### **19.2 Przykładowe Wyniki Optymalizacji**

**Output: Wave Solution (JSON)**

{  
  "optimization\_id": "20251010\_084523",  
  "policy": "POLITYKA\_2",  
  "algorithm": "OR-Tools VRP",  
  "input\_summary": {  
    "total\_shipments": 247,  
    "single\_piece": 89,  
    "multi\_piece": 158,  
    "total\_volume\_l": 18473.5,  
    "date\_range": \["2025-10-11", "2025-10-11"\]  
  },  
  "waves": \[  
    {  
      "wave\_id": 1,  
      "wave\_type": "SWC",  
      "sw\_nr": "AUTO\_SWC\_001",  
      "shipments": \[830061, 830065, 830072, 830079, 830081, 830092, 830103\],  
      "num\_shipments": 7,  
      "total\_volume\_l": 287.5,  
      "volume\_utilization\_pct": 28.75,  
      "channel": "B2C",  
      "locations\_visited": \[  
        "WW1-01-A-003", "WW1-02-A-012", "WW1-03-A-015",   
        "WW1-05-A-032", "WW1-05-A-041", "WW1-07-A-051"  
      \],  
      "route\_order": \[  
        "WW1-01-A-003", "WW1-02-A-012", "WW1-03-A-015",  
        "WW1-05-A-032", "WW1-05-A-041", "WW1-07-A-051"  
      \],  
      "total\_distance\_m": 124.3,  
      "aisles\_visited": \[1, 2, 3, 5, 7\],  
      "num\_aisles": 5,  
      "created\_at": "2025-10-10T08:45:23Z"  
    },  
    {  
      "wave\_id": 2,  
      "wave\_type": "SWC",  
      "sw\_nr": "AUTO\_SWC\_002",  
      "shipments": \[830042, 830048, 830051, 830055, 830060\],  
      "num\_shipments": 5,  
      "total\_volume\_l": 423.8,  
      "volume\_utilization\_pct": 42.38,  
      "channel": "B2C",  
      "locations\_visited": \[  
        "WW1-08-A-063", "WW1-09-A-072", "WW1-11-A-089", "WW1-12-A-068"  
      \],  
      "route\_order": \[  
        "WW1-08-A-063", "WW1-09-A-072", "WW1-11-A-089", "WW1-12-A-068"  
      \],  
      "total\_distance\_m": 98.7,  
      "aisles\_visited": \[8, 9, 11, 12\],  
      "num\_aisles": 4,  
      "created\_at": "2025-10-10T08:45:23Z"  
    }  
    // ... więcej fal  
  \],  
  "summary": {  
    "total\_waves": 12,  
    "total\_distance\_m": 3180.4,  
    "avg\_distance\_per\_wave\_m": 265.0,  
    "median\_distance\_m": 258.5,  
    "avg\_volume\_utilization\_pct": 89.2,  
    "avg\_shipments\_per\_wave": 20.6,  
    "computation\_time\_s": 7.3,  
    "all\_shipments\_assigned": true,  
    "constraints\_satisfied": true  
  },  
  "comparison\_with\_policy1": {  
    "policy1\_waves": 15,  
    "policy1\_distance\_m": 4250.0,  
    "wave\_reduction\_pct": 20.0,  
    "distance\_reduction\_pct": 25.2,  
    "distance\_saved\_m": 1069.6,  
    "p\_value": 0.003,  
    "statistically\_significant": true  
  }  
}

### **19.3 Przykładowy SQL Insert do Tabel Pośrednich**

\-- 1\. Utworzenie nagłówka fali (status CR)  
INSERT INTO IFC\_L4S.SH\_SHIP\_WAVES (  
    SW\_ID, SW\_NR, WAVE\_TYPE, FIRM\_NR, INFO, STATUS, LM\_DATE, COM1  
)  
VALUES (  
    100001,  \-- Nadany przez aplikację Logwin  
    NULL,    \-- Nadany przez Qguar po imporcie  
    'SWC',  
    'LIE',  
    'POLITYKA\_2, OR-Tools VRP, Auto-generated',  
    'CR',    \-- Created, w trakcie dodawania wysyłek  
    SYSDATE,  
    'Wave 1 of 12'  
);

\-- 2\. Dodanie wysyłek do fali  
INSERT INTO IFC\_L4S.SH\_SHIP\_WAVE\_ITEMS (SW\_ID, SHIPMENT\_ID, COM1)  
VALUES (100001, 830061, NULL);

INSERT INTO IFC\_L4S.SH\_SHIP\_WAVE\_ITEMS (SW\_ID, SHIPMENT\_ID, COM1)  
VALUES (100001, 830065, NULL);

INSERT INTO IFC\_L4S.SH\_SHIP\_WAVE\_ITEMS (SW\_ID, SHIPMENT\_ID, COM1)  
VALUES (100001, 830072, NULL);

\-- ... więcej wysyłek

\-- 3\. Finalizacja fali (zmiana statusu na OK \- gotowa do pobrania)  
UPDATE IFC\_L4S.SH\_SHIP\_WAVES  
SET STATUS \= 'OK', LM\_DATE \= SYSDATE  
WHERE SW\_ID \= 100001;

\-- 4\. Qguar Job automatycznie pobierze falę gdzie STATUS \= 'OK'  
\-- 5\. Po pobraniu Qguar zmieni STATUS na 'CF' (confirmed) lub 'ER' (error)

---

## **20\. Changelog Specyfikacji**

| Wersja | Data | Autor | Zmiany |
| ----- | ----- | ----- | ----- |
| 1.0 | 2025-10-10 | Initial | Pierwsza wersja specyfikacji |
| 2.0 | 2025-10-10 | Extended | Dodano: polityki konsolidacji, OR-Tools, wizualizacje, szczegóły implementacji |

---

## **21\. Zatwierdzenie Specyfikacji**

**Przed rozpoczęciem implementacji, niniejsza specyfikacja wymaga zatwierdzenia przez:**

* \[ \] **Grzegorz Sosnowski** (Logwin) \- Zakres biznesowy i operacyjny  
* \[ \] **Arkadiusz Sobczyk** (Logwin LAS) \- Zakres techniczny i integracja  
* \[ \] **Michał Dombek** (Logwin Operacje) \- Wymagania magazynowe  
* \[ \] **Paulina Rówińska** (Quantum) \- Zakres po stronie WMS Qguar  
* \[ \] **\[Developer Name\]** \- Potwierdzenie wykonalności technicznej

**Podpisy/Akceptacja:**

\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_    Data: \_\_\_\_\_\_\_\_\_\_  
Grzegorz Sosnowski

\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_    Data: \_\_\_\_\_\_\_\_\_\_  
Arkadiusz Sobczyk

\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_    Data: \_\_\_\_\_\_\_\_\_\_  
Michał Dombek

\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_    Data: \_\_\_\_\_\_\_\_\_\_  
Paulina Rówińska

\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_    Data: \_\_\_\_\_\_\_\_\_\_  
\[Developer Name\]

---

**KONIEC SPECYFIKACJI**

---

## **22\. Quick Reference dla Claude (AI Assistant)**

### **Dla przyszłych sesji kodowania, pamiętaj:**

**Główne założenia:**

* 1 fala \= 1 wózek \= max 1000L \= max 6 (B2B) lub 20 (B2C) wysyłek  
* Cel: Minimalizuj metry pokonane (główny KPI)  
* Dwie polityki do porównania (rozdzielne vs konsolidacja)

**Stack:**

* Python 3.10+, pandas, numpy, oracledb, ortools, scipy, plotly, streamlit

**Kluczowe moduły:**

1. `data/loaders.py` \- zaciąganie z Oracle  
2. `data/converters.py` \- WMS lokalizacje → (x,y)  
3. `optimization/ortools_vrp.py` \- główny solver  
4. `visualization/warehouse_map.py` \- mapa Plotly  
5. `streamlit_app.py` \- UI

**Problem konwersji lokalizacji:**

* System WMS: `WW1-12-A-068` \+ `cardinal_nr` \+ `sp_class`  
* Cel: (x, y) w metrach  
* Wyzwanie: Kartonowe (6/moduł) vs paletowe (3/moduł) ale ta sama numeracja  
* Rozwiązanie: `physical_module = (cardinal_nr - 1) // places_per_module + 1`

**Polityki:**

* POLITYKA 1: `order_kind='S'` → POZA SORTEREM, `order_kind='M'` → SWC  
* POLITYKA 2: Wszystkie → SWC (mieszane)

**Workflow:** Load → Preprocess → Convert → Optimize → Visualize → Export to Oracle

**Sukces:**

* Redukcja metrów \>20%  
* Czas obliczeń \<60s  
* Wszystkie constrainty spełnione  
* UI działający w Streamlit

---

**Ta specyfikacja jest kompletna i gotowa do użycia jako instrukcja dla developera (lub Claude) do implementacji systemu optymalizacji fal pikingowych.**

