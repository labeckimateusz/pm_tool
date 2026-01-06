# AI Assistant - Dual Mode (User & Developer)

**Feature**: Chatbot z dwoma trybami dla różnych typów użytkowników
**Status**: ✅ Implemented
**Date**: 2025-12-12

---

## 🎯 Problem Rozwiązany

Pierwotny chatbot odpowiadał jak deweloper - podawał ścieżki do plików YAML, kod źródłowy, techniczne szczegóły. To było nieprzydatne dla operatorów magazynu, którzy potrzebują instrukcji UI.

**Przykład złej odpowiedzi:**
```
Q: Gdzie zmienić wagę dla fali?
A: ❌ Edytuj plik config/warehouse_setup.yaml
      i zmień parametr max_weight_b2c_kg
```

**Problem:** Operator magazynu nie powinien edytować plików konfiguracyjnych!

---

## ✅ Rozwiązanie: Dual Mode

Chatbot ma teraz **2 tryby**:

### 1️⃣ **User Mode** (domyślny)
**Dla**: Operatorzy magazynu, shift managerzy, użytkownicy końcowi

**Charakterystyka:**
- ✅ Instrukcje krok po kroku w UI
- ✅ Brak kodu i plików
- ✅ Proste, praktyczne odpowiedzi
- ✅ Skupienie na interfejsie aplikacji

**Przykład odpowiedzi:**
```
Q: Gdzie zmienić wagę dla fali B2C?
A: ✅ 1. Otwórz aplikację na http://localhost:8501
      2. Przejdź do zakładki '📦 Wave Planning & Optimization'
      3. Kliknij '⚙️ Configuration'
      4. Znajdź pole 'Max Weight (kg)' w sekcji B2C Constraints
      5. Zmień wartość
      6. Kliknij '💾 Save Configuration'
```

### 2️⃣ **Developer Mode**
**Dla**: Deweloperzy, administratorzy systemu, tech support

**Charakterystyka:**
- ✅ Dokładne ścieżki plików
- ✅ Przykłady kodu
- ✅ Architektura techniczna
- ✅ Linki do dokumentacji
- ✅ Nazwy klas, funkcji, parametrów

**Przykład odpowiedzi:**
```
Q: Gdzie zmienić wagę dla fali B2C?
A: ✅ Config file: config/warehouse_setup.yaml

      Parameter: max_weight_b2c_kg

      Kod (wave_planning_tab.py:76):
      b2c_weight = st.number_input(
          "Max Weight (kg)",
          value=float(opt_config.get('wave_constraints', {})
                     .get('B2C', {}).get('max_weight_kg', 50.0))
      )

      Dokumentacja: docs/02-specifications/features/FEAT-003-wave-planning.md
```

---

## 🖥️ Jak Używać w UI

### Zmiana Trybu

1. Otwórz aplikację: `http://localhost:8501`
2. Przejdź do zakładki **🤖 AI Assistant**
3. W prawej kolumnie (⚙️ Settings) znajdziesz:
   ```
   🎯 Assistant Mode
   ○ 👤 User Mode
   ○ 💻 Developer Mode
   ```
4. Wybierz tryb odpowiedni dla Ciebie
5. Zadaj pytanie w chatbocie

### Pytania Przykładowe

#### User Mode (operatorzy magazynu):
- "Gdzie zmienić limity wagi dla fal?"
- "Jak załadować dane z Excela?"
- "Co oznacza błąd Distance calculation failed?"
- "Jak utworzyć nowe fale?"

#### Developer Mode (deweloperzy):
- "Pokaż kod distance matrix"
- "Gdzie jest implementacja wave planning?"
- "Jak działa converter lokalizacji?"
- "Jakie pliki odpowiadają za optymalizację?"

---

## 🛠️ Implementacja Techniczna

### Kod Backend (app/services/ai_service.py)

```python
def ask(self, query: str, use_smart_model: bool = False, mode: str = "user") -> str:
    """
    Args:
        query: Pytanie użytkownika
        use_smart_model: True = qwen2.5-coder:7b, False = qwen2.5-coder:3b
        mode: "user" lub "developer"
    """
    if mode == "developer":
        system_prompt = self._get_developer_prompt()
    else:
        system_prompt = self._get_user_prompt()

    # ... RAG query z odpowiednim promptem
```

### Prompty Systemowe

**User Prompt:**
- Skupienie na UI
- Instrukcje krok po kroku
- Unikanie technicznego żargonu
- Wskazywanie zakładek w interfejsie

**Developer Prompt:**
- Ścieżki plików źródłowych
- Przykłady kodu z kontekstu
- Architektura systemu
- Linki do dokumentacji

### UI (app/ui/tabs/ai_assistant_tab.py)

```python
# Mode selector
mode = st.radio(
    "🎯 Assistant Mode",
    ["👤 User Mode", "💻 Developer Mode"],
    help=(
        "User Mode: UI instructions for warehouse operators\n"
        "Developer Mode: Code, files, technical details"
    )
)
assistant_mode = "developer" if "Developer" in mode else "user"

# Call with mode
response = service.ask(prompt, mode=assistant_mode)
```

---

## 📊 Porównanie Odpowiedzi

### Pytanie: "Jak zmienić maksymalną wagę fali?"

| Aspekt | User Mode | Developer Mode |
|--------|-----------|----------------|
| Ścieżka pliku | ❌ Nie pokazuje | ✅ `src/.../warehouse_setup.yaml` |
| Instrukcje UI | ✅ Krok po kroku | ⚠️ Opcjonalnie |
| Kod źródłowy | ❌ Nie pokazuje | ✅ Przykłady kodu |
| Dokumentacja | ❌ Nie linkuje | ✅ Linki do docs |
| Język | Prosty, praktyczny | Techniczny |

---

## 🎨 UI Layout

```
┌─────────────────────────────────────┬──────────────────┐
│ 🤖 Chat Area                        │ ⚙️ Settings      │
│                                     │                  │
│ User: Gdzie zmienić wagę?           │ 🎯 Assistant Mode│
│                                     │ ⦿ 👤 User Mode   │
│ Assistant:                          │ ○ 💻 Developer   │
│ 1. Open http://localhost:8501       │                  │
│ 2. Go to Wave Planning              │ ─────────────── │
│ 3. Click Configuration               │                  │
│ ...                                 │ 🧠 Brain Power   │
│                                     │ ⦿ ⚡ Fast (3B)   │
│ [Input: Type your question...]      │ ○ 🧠 Smart (7B)  │
└─────────────────────────────────────┴──────────────────┘
```

---

## 🚀 Testowanie

### Test Manualny

1. Otwórz UI: `http://localhost:8501`
2. Przejdź do **🤖 AI Assistant**
3. Wybierz **👤 User Mode**
4. Zadaj pytanie: "Gdzie zmienić limit wagi?"
5. Sprawdź czy odpowiedź zawiera instrukcje UI (bez kodu)
6. Przełącz na **💻 Developer Mode**
7. Zadaj to samo pytanie
8. Sprawdź czy odpowiedź zawiera ścieżki plików i kod

### Test Automatyczny

```bash
# Test dwóch trybów
python scripts/test_dual_mode.py
```

---

## 📝 Wielojęzyczność

Oba tryby obsługują:
- 🇵🇱 **Polski** - dla operatorów w Polsce
- 🇺🇦 **Ukraiński** - dla operatorów z Ukrainy
- 🇬🇧 **Angielski** - język uniwersalny

**Przykład (ukraiński):**
```
Q: Де налаштувати вагу хвилі?
A: [Instrukcje w języku ukraińskim]
```

---

## 🎓 Kiedy Używać Którego Trybu?

### Użyj **User Mode** jeśli:
- ❓ Pytasz "gdzie kliknąć w aplikacji?"
- ❓ Chcesz zmienić konfigurację przez UI
- ❓ Szukasz pomocy w codziennej pracy
- ❓ Nie jesteś deweloperem

### Użyj **Developer Mode** jeśli:
- 🔧 Debugujesz kod
- 🔧 Szukasz implementacji funkcji
- 🔧 Potrzebujesz ścieżek plików
- 🔧 Rozwijasz nowe funkcje
- 🔧 Piszesz dokumentację techniczną

---

## 🔮 Future Improvements

1. **Auto-detect mode** - chatbot sam wykrywa czy pytanie jest techniczne
2. **Hybrid mode** - odpowiada z UI + podaje ścieżkę dla zainteresowanych
3. **Admin mode** - specjalny tryb dla administratorów systemu
4. **Context switching** - "Przełącz się na developer mode" w trakcie rozmowy
5. **Custom prompts** - użytkownik może edytować system prompt

---

## ✅ Status

- ✅ Backend implementation (ai_service.py)
- ✅ UI controls (ai_assistant_tab.py)
- ✅ User prompt (UI-focused)
- ✅ Developer prompt (code-focused)
- ✅ Multilingual support (PL, UA, EN)
- ✅ Mode persistence in chat session
- ✅ Testing scripts

**Ready for Production** 🚀
