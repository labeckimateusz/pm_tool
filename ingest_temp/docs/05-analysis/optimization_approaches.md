# Porównanie Algorytmów Optymalizacji dla Problemu Pikinowego

Ten dokument podsumowuje różne podejścia algorytmiczne do problemu tworzenia fal pikingowych, uwzględniając kluczowe ograniczenia biznesowe.

## Kluczowe Ograniczenie: Narzucona Trasa Monotoniczna

Najważniejszym warunkiem brzegowym, który definiuje naturę problemu, jest wymóg, aby piker poruszał się po magazynie w kolejności rosnących numerów porządkowych lokalizacji (`cardinal_nr`).

Oznacza to, że **problem nie polega na znalezieniu najkrótszej trasy wewnątrz fali** (jak w klasycznym Problemie Komiwojażera), ponieważ trasa ta jest z góry narzucona.

Głównym wyzwaniem optymalizacyjnym staje się więc **optymalny podział zamówień na grupy (fale)** tak, aby suma dystansów tych z góry zdefiniowanych tras była jak najmniejsza. Jest to problem z klasy **Problemów Podziału Zbioru (Set Partitioning Problem)**.

---

## 1. Algorytm Bazowy (Heurystyka Michała Dombka)

Jest to prosta heurystyka służąca do szybkiego grupowania zamówień.

### Jak to działa?
1.  **Kryterium Sortowania:** Dla każdego zamówienia identyfikowana jest "ostatnia alejka" (o najwyższym numerze).
2.  **Sortowanie:** Wszystkie zamówienia są sortowane rosnąco według numeru tej "ostatniej alejki".
3.  **Grupowanie "Chciwe":** System przechodzi przez posortowaną listę i dodaje kolejne zamówienia do bieżącej fali, dopóki nie zostanie naruszony limit (objętości, liczby zamówień itp.). Gdy fala jest pełna, tworzona jest nowa.

### Zalety
*   **Szybkość:** Bardzo szybki w działaniu.
*   **Prostota:** Łatwy do zaimplementowania i zrozumienia.

### Wady
*   **Suboptymalność:** Kryterium "ostatniej alejki" jest bardzo słabym wskaźnikiem tego, czy zamówienia do siebie pasują. Może prowadzić do tworzenia długich i nieefektywnych tras.
*   **Brak globalnego spojrzenia:** Decyzje o grupowaniu są podejmowane sekwencyjnie i nie mogą być później poprawione.

---

## 2. Algorytmy-Kandydaci (Lepsze Podejścia do Grupowania)

Poniższe algorytmy oferują bardziej zaawansowane strategie grupowania zamówień, co powinno prowadzić do znacznej redukcji całkowitego dystansu.

### Kandydat 1: Inteligentna Heurystyka Chciwa (Greedy with Better Cost Function)

Jest to ewolucja prostego algorytmu chciwego, która podejmuje znacznie bardziej świadome decyzje.

#### Jak to działa?
Zamiast sortować wszystko na początku, fale budowane są dynamicznie.
1.  Zacznij z pustą falą.
2.  Dla każdego zamówienia, które nie zostało jeszcze przypisane, oblicz **"koszt dołączenia"** go do bieżącej fali. Koszt ten to różnica w dystansie: `(dystans fali Z nowym zamówieniem) - (dystans fali BEZ nowego zamówienia)`.
3.  Wybierz i dodaj do fali to zamówienie, które ma **najniższy "koszt dołączenia"**.
4.  Powtarzaj proces, aż fala będzie pełna. Następnie zacznij nową.

#### Dlaczego jest lepszy?
W każdym kroku algorytm wybiera zamówienie, które geometrycznie najlepiej pasuje do aktualnej fali, co prowadzi do tworzenia bardziej zwartych i efektywnych tras.

### Kandydat 2: Metaheurystyki (np. Tabu Search, Algorytmy Genetyczne)

Są to zaawansowane algorytmy przeszukujące, idealne do złożonych problemów z grupowaniem, gdzie funkcja kosztu jest nietrywialna.

#### Jak to działa (przykład Tabu Search)?
1.  **Rozwiązanie Początkowe:** Zacznij od dowolnego kompletnego podziału zamówień na fale (np. z algorytmu bazowego).
2.  **Definicja "Ruchu":** Zdefiniuj "ruch" jako drobną modyfikację, np. **przeniesienie jednego zamówienia z fali A do fali B**.
3.  **Przeszukiwanie Sąsiedztwa:** Systematycznie sprawdzaj "ruchy" w poszukiwaniu takiego, który najbardziej redukuje sumę dystansów.
4.  **Ulepszanie:** Wykonaj najlepszy znaleziony ruch. Aby uniknąć zapętlenia, ruchy są tymczasowo blokowane na "liście tabu".
5.  **Iteracje:** Powtarzaj proces, ciągle ulepszając pierwotne rozwiązanie.

#### Dlaczego jest lepszy?
W przeciwieństwie do heurystyk chciwych, które nigdy nie cofają swoich decyzji, metaheurystyki potrafią aktywnie reorganizować zamówienia między falami, aby "wydostać się" z nieoptymalnych konfiguracji i znaleźć znacznie lepsze, globalne rozwiązanie.

### Kandydat 3: Klastrowanie Przestrzenne (np. K-Means)

Jest to intuicyjne podejście polegające na grupowaniu zamówień, które są blisko siebie w magazynie.

#### Jak to działa?
1.  **Reprezentacja:** Każde zamówienie jest reprezentowane jako punkt w przestrzeni (np. jako środek ciężkości jego lokalizacji).
2.  **Klastrowanie:** Algorytm (np. K-Means) grupuje te punkty w `K` klastrów.
3.  **Tworzenie Fal:** Zamówienia należące do tego samego klastra tworzą jedną falę.

#### Zalety
*   **Intuicyjność i szybkość.**
*   **Dobre do "zonowania" magazynu.**

#### Wady (Dlaczego jest problematyczne)
*   **Ignorowanie Ograniczeń:** Największa wada. Standardowe algorytmy klastrowania nie uwzględniają limitów objętości, wagi czy liczby zamówień. Tworzą "klastry", które nie są prawidłowymi "falami".
*   **Wymaga Poprawek:** Wynik klastrowania wymagałby skomplikowanej logiki do podziału nieprawidłowych klastrów, co niweczy prostotę tego podejścia.
*   **Utrata Informacji:** Reprezentowanie zamówienia jako pojedynczego punktu (centroidu) jest dużym uproszczeniem, które może prowadzić do błędnych decyzji o grupowaniu.
