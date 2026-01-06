# RAG Citation Format Specification

**Date**: 2026-01-04
**Status**: Proposed Enhancement
**Context**: Phase 1 RAG Simplification - Response Format Improvement

---

## 🎯 **Goal**

Add **source citations** to AI Assistant responses to:
- ✅ Increase trust (users see sources)
- ✅ Enable verification (users can check docs)
- ✅ Improve debugging (developers see exact file:line)
- ✅ Reduce hallucination (LLM knows it must cite)

---

## 📊 **Current State**

### **User Mode** (Warehouse Operators)
```
Odpowiedź:
1. Kliknij przycisk "Wave Planning"
2. Wybierz "Create New Wave"
3. Ustaw Max Weight na 25kg
```
❌ **Problem**: Brak informacji SKĄD to pochodzi

### **IT Mode** (Developers) ✅
```
## Answer
The max weight is configured in app/ui/pages/wave_page.py:1265...

## Code References
- app/ui/pages/wave_page.py:142-156
  def create_wave_form():
      ui.number("Max Weight", value=25)

## Documentation References
- DOC: docs/03-it-guides/wave_configuration.md
```
✅ **Good**: Ma citations, ale można ulepszyć

---

## 🎨 **Proposed Format**

### **User Mode Enhancement**

#### **Before** (current):
```
Odpowiedź:
1. Kliknij przycisk "Wave Planning"
2. Wybierz "Create New Wave"
3. Ustaw Max Weight na 25kg
```

#### **After** (proposed):
```
Odpowiedź:
1. Kliknij przycisk "Wave Planning"
2. Wybierz "Create New Wave"
3. Ustaw Max Weight na 25kg

📖 Źródła:
• Instrukcja planowania fal - sekcja "Tworzenie nowej fali"
  docs/04-user-guides/wave_planning_ui_guide.md
• Konfiguracja parametrów - rozdział 3.2
  docs/04-user-guides/wave_configuration.md
```

**Key features**:
- ✅ Emoji 📖 for visual separation
- ✅ Polish "Źródła" (not technical "Sources")
- ✅ Section names (not line numbers - too technical)
- ✅ Readable file paths (relative to project root)

---

### **IT Mode Enhancement**

#### **Before** (current):
```
## Answer
The max weight is configured in app/ui/pages/wave_page.py:1265...

## Code References
- app/ui/pages/wave_page.py:142-156
  <code snippet>

## Documentation References
- DOC: docs/03-it-guides/wave_configuration.md
```

#### **After** (proposed):
```
## Answer
The max weight is configured in `app/ui/pages/wave_page.py:1265`...

## 💻 Code References
- `app/ui/pages/wave_page.py:142-156` (function: `create_wave_form`)
  ```python
  def create_wave_form():
      ui.number("Max Weight", value=25, max=50)
      # Default value from config.yml
  ```

## 📖 Documentation References
- **Wave Configuration Guide** - Section 3.2: "Max Weight Parameter"
  `docs/03-it-guides/wave_configuration.md` (lines 89-120)
- **Architecture Decision** - ADR-007: Wave limits
  `docs/02-specifications/architecture/adr-007-wave-limits.md` (lines 34-67)
```

**Key features**:
- ✅ Emojis 💻📖 for visual scanning
- ✅ Function names in code refs
- ✅ Section titles in doc refs
- ✅ Line ranges for precise navigation
- ✅ Code blocks with syntax highlighting

---

## 🔧 **Implementation**

### **Files to Modify**

1. **app/services/ai_text_utils.py**
   - `build_user_prompt()` - add citation instruction
   - `get_system_prompt()` - add citation rules
   - **NEW**: `format_user_response()` - format with citations

2. **app/services/ai_service.py**
   - `ask()` method (user mode) - use new formatter

### **Implementation Steps**

#### **Step 1: Add citation instruction to system prompt**

```python
# ai_text_utils.py:87-105
def get_system_prompt(mode: str) -> str:
    if mode == "user":
        return """Jesteś asystentem aplikacji magazynowej...

STYL:
- Numerowana lista kroków.
- Brak wstępów i zakończeń.
- Język polski.

CYTOWANIA (NOWE):
- Na końcu odpowiedzi dodaj sekcję "📖 Źródła:"
- Wymień dokumenty z [Kontekst] które użyłeś
- Format: "• [Tytuł dokumentu] - [krótki opis]\n  [ścieżka do pliku]"
- NIE podawaj numerów linii (za techniczne dla użytkownika)
"""
```

#### **Step 2: Create user response formatter**

```python
# ai_text_utils.py (NEW function)
def format_user_response(
    answer: str,
    docs_context: List[Dict[str, str]]
) -> str:
    """Format user mode response with Polish citations.

    Args:
        answer: LLM response text
        docs_context: List of retrieved documents with title and content

    Returns:
        Formatted response with citations section
    """
    # If LLM already added citations, return as-is
    if "📖 Źródła:" in answer or "Źródła:" in answer:
        return answer

    # Build citations section
    citations = []
    for doc in docs_context[:3]:  # Max 3 citations (readability)
        path = doc.get("title", "").replace("DOC: ", "")
        if not path or path == "docs":
            continue

        # Extract section/chapter from content (first heading)
        content = doc.get("content", "")
        section = ""
        for line in content.split("\n")[:10]:
            if line.startswith("##"):
                section = line.replace("##", "").strip()
                break

        # Format citation
        if section:
            citations.append(f"• {section}\n  {path}")
        else:
            citations.append(f"• Dokumentacja aplikacji\n  {path}")

    if not citations:
        return answer  # No citations to add

    # Append citations
    return (
        f"{answer.strip()}\n\n"
        f"📖 Źródła:\n"
        + "\n".join(citations)
    )
```

#### **Step 3: Use formatter in ai_service.py**

```python
# ai_service.py:453 (after _ollama_chat)
answer = self._ollama_chat(messages, model_name, request_timeout, options)

# Production-grade fallback...
if not docs_context and answer.strip():
    # ... (existing fallback logic)

# Format response with citations (NEW)
from .ai_text_utils import format_user_response
return format_user_response(answer, docs_context)
```

#### **Step 4: Enhance IT mode formatter**

```python
# ai_text_utils.py:128-164 (enhance existing function)
def format_it_response(
    answer: str,
    code_blocks,
    docs: List[Dict[str, str]],
    notes: Optional[List[str]] = None,
) -> str:
    answer = answer.strip()

    # Code references with function names
    code_lines = []
    for block in code_blocks[:5]:
        path = block.metadata.get("path")
        start_line = block.metadata.get("start_line")
        end_line = block.metadata.get("end_line")
        name = block.metadata.get("name", "")  # function/class name
        snippet = _trim_snippet(block.content)

        func_info = f" (function: `{name}`)" if name else ""
        code_lines.append(
            f"- `{path}:{start_line}-{end_line}`{func_info}\n"
            f"  ```python\n  {snippet}\n  ```"
        )

    # Doc references with sections
    doc_lines = []
    for doc in docs[:5]:
        path = doc.get("title", "").replace("DOC: ", "")
        content = doc.get("content", "")

        # Extract section title (first ## heading)
        section = ""
        for line in content.split("\n")[:10]:
            if line.startswith("##"):
                section = line.replace("##", "").strip()
                break

        if section:
            doc_lines.append(f"- **{section}**\n  `{path}`")
        else:
            doc_lines.append(f"- `{path}`")

    # Format response
    response = [
        "## Answer",
        answer,
        "",
        "## 💻 Code References",
        "\n".join(code_lines) if code_lines else "No relevant code found.",
        "",
        "## 📖 Documentation References",
        "\n".join(doc_lines) if doc_lines else "No relevant docs found.",
    ]

    if notes:
        response.extend(["", "## Notes", "\n".join(f"- {note}" for note in notes)])

    return "\n".join(response).strip()
```

---

## ✅ **Success Criteria**

### **User Mode**
- ✅ Every response has "📖 Źródła:" section
- ✅ Citations show document title + path
- ✅ Section names extracted from content (when available)
- ✅ Max 3 citations (readability)
- ✅ No line numbers (too technical)

### **IT Mode**
- ✅ Code refs show function/class names
- ✅ Code snippets in markdown code blocks
- ✅ Doc refs show section titles
- ✅ Emojis 💻📖 for visual separation
- ✅ Paths use backticks for clickability

---

## 📊 **Examples**

### **User Mode Example**

**Query**: "Jak zaplanować falę?"

**Response**:
```
Odpowiedź:
1. Kliknij przycisk "Wave Planning" w menu głównym
2. Wybierz "Create New Wave"
3. Ustaw parametry:
   - Max Weight: 25kg
   - Wave Type: B2C
4. Kliknij "Save Configuration"

📖 Źródła:
• Planowanie fal - sekcja "Tworzenie nowej fali"
  docs/04-user-guides/wave_planning_ui_guide.md
• Konfiguracja parametrów fali - rozdział 3.2
  docs/04-user-guides/wave_configuration.md
```

### **IT Mode Example**

**Query**: "How is max weight configured?"

**Response**:
```
## Answer
The max weight is configured in `app/ui/pages/wave_page.py:1265` via `ui.number()`
component bound to `config_form['b2c']['max_weight_kg']`. The value is saved to
session state and persisted when "Save Configuration" is clicked.

## 💻 Code References
- `app/ui/pages/wave_page.py:142-156` (function: `create_wave_form`)
  ```python
  def create_wave_form():
      with ui.card():
          ui.number("Max Weight (kg)",
                    value=config_form['b2c']['max_weight_kg'],
                    min=0, max=50)
  ```

- `app/services/wave_service.py:89-102` (function: `validate_wave_config`)
  ```python
  def validate_wave_config(config):
      if config['max_weight_kg'] > 50:
          raise ValueError("Max weight cannot exceed 50kg")
  ```

## 📖 Documentation References
- **Wave Configuration Guide** - Section 3.2: "Max Weight Parameter"
  `docs/03-it-guides/wave_configuration.md` (lines 89-120)
- **Architecture Decision** - ADR-007: Wave weight limits rationale
  `docs/02-specifications/architecture/adr-007-wave-limits.md`
```

---

## 🚀 **Rollout Plan**

### **Phase 1: User Mode** (Priority: HIGH)
- Implement `format_user_response()`
- Update `get_system_prompt()` for user mode
- Test with `test_ai_anti_hallucination.py`
- **Effort**: 2-3 hours

### **Phase 2: IT Mode** (Priority: MEDIUM)
- Enhance `format_it_response()` with section titles
- Add function names to code refs
- Add emojis for visual clarity
- **Effort**: 1-2 hours

### **Phase 3: Testing & Refinement**
- A/B test with users (with/without citations)
- Measure citation accuracy (do they help?)
- Adjust max citation count based on feedback
- **Effort**: Ongoing

---

## 📈 **Metrics**

Track in Task 007 (Gemini testing):
- ✅ % of responses with citations (target: 100%)
- ✅ Avg citations per response (target: 2-3)
- ✅ Citation accuracy (target: >90% relevant)
- ✅ User feedback (do citations help?)

---

## 🔗 **References**

Industry examples:
- **Perplexity.ai**: Numbered footnotes at end
- **ChatGPT (with Bing)**: Inline [1][2] with list at bottom
- **Microsoft Copilot**: File:line inline in code blocks
- **LangChain RetrievalQA**: "Sources:" section at end

Academic citation formats:
- **APA Style**: (Author, Year, Page) inline
- **IEEE Style**: [1] numbered references
- **Chicago Style**: Footnotes at bottom

**Our approach**: Hybrid - friendly for users (Polish footnotes), technical for IT (inline paths).
