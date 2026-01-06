# Przewodnik: Planowanie Fal (Wave Planning)

**Dla:** Operatorzy magazynu, planistów logistycznych
**Aplikacja:** Liewood Wave Optimizer
**Adres:** http://localhost:8080/wave

---

## Jak Ustawić Maksymalną Wagę Fali

### Dla Fal B2C (zamówienia konsumenckie)

1. Otwórz stronę **"Wave Planning"** w menu głównym
2. Przewiń w dół do sekcji **"Wave Constraints Configuration"**
3. Po lewej stronie znajdź kartę **"B2C Constraints"**
4. W polu **"Max Weight (kg)"** wpisz nową wartość (domyślnie: 25 kg)
5. Przewiń na dół strony
6. Kliknij przycisk **"Save Configuration"** (niebieski, z ikoną dyskietki)
7. Zobaczysz komunikat potwierdzający: "Configuration saved successfully"

**Uwaga:** Wartość musi być między 1 a 100 kg.

### Dla Fal B2B (zamówienia biznesowe)

1. Otwórz stronę **"Wave Planning"** w menu głównym
2. Przewiń w dół do sekcji **"Wave Constraints Configuration"**
3. Po prawej stronie znajdź kartę **"B2B Constraints"**
4. W polu **"Max Weight (kg)"** wpisz nową wartość (domyślnie: 100 kg)
5. Przewiń na dół strony
6. Kliknij przycisk **"Save Configuration"**
7. Zobaczysz komunikat potwierdzający: "Configuration saved successfully"

**Uwaga:** Wartość musi być między 1 a 200 kg.

---

## Jak Zmienić Maksymalną Objętość Fali

### Dla Fal B2C

1. Otwórz stronę **"Wave Planning"**
2. Sekcja **"Wave Constraints Configuration"**
3. Karta **"B2C Constraints"**
4. Pole **"Max Volume (m³)"** - wpisz nową wartość (domyślnie: 1.0 m³)
5. Kliknij **"Save Configuration"**

### Dla Fal B2B

1. Otwórz stronę **"Wave Planning"**
2. Sekcja **"Wave Constraints Configuration"**
3. Karta **"B2B Constraints"**
4. Pole **"Max Volume (m³)"** - wpisz nową wartość (domyślnie: 1.0 m³)
5. Kliknij **"Save Configuration"**

---

## Jak Zmienić Maksymalną Liczbę Przesyłek w Fali

### Dla Fal B2C

1. Otwórz stronę **"Wave Planning"**
2. Sekcja **"Wave Constraints Configuration"**
3. Karta **"B2C Constraints"**
4. Pole **"Max Shipments"** - wpisz nową wartość (domyślnie: 20)
5. Kliknij **"Save Configuration"**

**Uwaga:** Wartość musi być między 1 a 50.

### Dla Fal B2B

1. Otwórz stronę **"Wave Planning"**
2. Sekcja **"Wave Constraints Configuration"**
3. Karta **"B2B Constraints"**
4. Pole **"Max Shipments"** - wpisz nową wartość (domyślnie: 6)
5. Kliknij **"Save Configuration"**

**Uwaga:** Wartość musi być między 1 a 20.

---

## Jak Uruchomić Planowanie Fali

### Krok po kroku

1. Na stronie **"Wave Planning"**
2. Przewiń do sekcji **"Run Wave Planning"** (zazwyczaj na górze strony)
3. Z listy rozwijanej **"Select Algorithm"** wybierz algorytm:
   - **"V4: Priority Rules (Winner 🏆)"** - najlepszy wynik (rekomendowany)
   - **"V2c: Distance-Aware (Optimal)"** - optymalizacja odległości
   - **"V3: SEED Savings"** - oszczędność czasu
   - Inne algorytmy - dla testów
4. (Opcjonalnie) Zaznacz pole **"Enable ILS Post-Optimization"** dla lepszych wyników
5. Kliknij zielony przycisk **"Run Wave Planning"**
6. Poczekaj na wyniki (zazwyczaj 5-15 sekund)
7. Wyniki pojawią się w tabeli poniżej

### Co oznaczają wyniki?

- **Wave ID** - numer fali
- **Orders** - liczba zamówień w fali
- **Items** - liczba pozycji do zebrania
- **Volume** - całkowita objętość (m³)
- **Weight** - całkowita waga (kg)
- **Distance** - przewidywana odległość do przebycia (metry)

---

## Co Zrobić Po Planowaniu Fal

### Eksport do Excel

1. Po otrzymaniu wyników planowania
2. Znajdź przycisk **"Export Waves"** (zazwyczaj pod tabelą wyników)
3. Kliknij przycisk
4. Plik Excel zostanie pobrany automatycznie do folderu "Pobrane"
5. Otwórz plik w Excel lub LibreOffice

**Nazwa pliku:** `waves_YYYY-MM-DD_HHMMSS.xlsx`

### Zapis do Oracle (baza danych)

1. Po otrzymaniu wyników planowania
2. Znajdź przycisk **"Save to Oracle"**
3. Kliknij przycisk
4. Poczekaj na potwierdzenie: "Waves saved to Oracle successfully"

**Uwaga:** Wymaga skonfigurowanego połączenia z bazą Oracle.

### Zobacz Mapę Trasy

1. W tabeli wyników
2. Kliknij na numer fali (np. "Wave 1")
3. Otworzy się mapa magazynu z trasą
4. Czerwone punkty - lokalizacje do odwiedzenia
5. Niebieska linia - optymalna trasa

---

## Opcje Planowania Fal

### Separate Single/Multi-piece Orders

**Co to robi:** Rozdziela zamówienia jednoartykułowe od wieloartykułowych

**Kiedy zaznaczyć:**
- Gdy chcesz szybsze fale dla pojedynczych produktów
- Gdy różne zespoły obsługują różne typy zamówień

**Jak włączyć:**
1. Sekcja **"Wave Planning Options"**
2. Zaznacz **"Separate Single/Multi-piece Orders"**
3. Kliknij **"Save Configuration"**

### Separate by Ship Date

**Co to robi:** Rozdziela zamówienia według daty wysyłki

**Kiedy zaznaczyć:**
- Gdy masz różne terminy wysyłki
- Gdy chcesz priorytetyzować pilne zamówienia

**Jak włączyć:**
1. Sekcja **"Wave Planning Options"**
2. Zaznacz **"Separate by Ship Date"**
3. Kliknij **"Save Configuration"**

### Keep Orders Together

**Co to robi:** Próbuje trzymać wszystkie pozycje z jednego zamówienia w tej samej fali

**Kiedy zaznaczyć:**
- Gdy ważne jest, aby całe zamówienie było w jednej fali
- Dla algorytmu V2 (M. Dombek)

**Jak włączyć:**
1. Sekcja **"Wave Planning Options"**
2. Zaznacz **"Keep Orders Together (M. Dombek V2)"**
3. Kliknij **"Save Configuration"**

**Uwaga:** Algorytm V1 ignoruje tę opcję.

---

## Najczęstsze Problemy

### Planowanie trwa bardzo długo (>30 sekund)

**Rozwiązanie:**
1. Sprawdź, czy wybrano algorytm ILS (jest najwolniejszy)
2. Wyłącz **"Enable ILS Post-Optimization"**
3. Wybierz prostszy algorytm (V1 lub V2)

### Wyniki pokazują "No waves created"

**Możliwe przyczyny:**
1. Brak danych wejściowych - sprawdź czy załadowano zamówienia
2. Zbyt restrykcyjne ograniczenia (waga/objętość za małe)
3. Błąd połączenia - sprawdź logi

**Rozwiązanie:**
1. Zwiększ **"Max Weight (kg)"** i **"Max Volume (m³)"**
2. Zwiększ **"Max Shipments"**
3. Sprawdź czy dane są załadowane

### Nie widzę przycisku "Save Configuration"

**Rozwiązanie:**
1. Przewiń stronę w dół do samego końca
2. Przycisk jest pod sekcją **"Wave Planning Options"**
3. Jeśli nadal nie widać - odśwież stronę (F5)

---

## Skróty Klawiszowe

Obecnie aplikacja nie ma skrótów klawiszowych. Wszystkie akcje wykonuj przez kliknięcia myszy.

---

## Kontakt

Jeśli masz pytania lub problemy:
1. Skorzystaj z **AI Assistant** (zakładka Chat w menu)
2. Zadaj pytanie po polsku
3. Asystent pomoże krok po kroku

**Przykładowe pytania do AI Assistant:**
- "Gdzie mogę ustawić wagę fali?"
- "Jak uruchomić planowanie fali?"
- "Gdzie eksportować wyniki?"
- "Co oznacza Max Weight?"

---

**Ostatnia aktualizacja:** 2025-12-29
**Wersja aplikacji:** feature/nicegui-modernization
**Port aplikacji:** 8080
