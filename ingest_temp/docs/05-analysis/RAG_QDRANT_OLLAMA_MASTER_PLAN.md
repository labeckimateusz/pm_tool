# Production RAG — Qdrant + Ollama (User + IT)

## 1. Cel projektu

Zbudować **local-first** system RAG oparty o Ollama i Qdrant, obsługujący dwa tryby pracy:

### User mode
- redukcja liczby ticketów,
- prowadzenie użytkownika po funkcjach i parametrach,
- odpowiedzi krótkie, proceduralne, checklisty,
- brak dostępu do kodu.

### IT mode
- szybkie przeszukiwanie dokumentacji, runbooków i kodu,
- wskazywanie konkretnych plików, sekcji i linii kodu,
- odpowiedzi w schemacie: diagnoza → test → fix → rollback,
- obowiązkowe cytowanie źródeł.

Projekt ma być **deterministyczny, debuggowalny i produkcyjny**.

---

## 2. Stack technologiczny

- Ollama — LLM + embeddings
- Qdrant — vector database
- Backend — FastAPI
- UI — NiceGUI
- Storage — lokalne pliki + repo z kodem

---

## 3. Modele (Ollama)

### 3.1 Embeddings (WYBIERZ JEDEN)

#### Rekomendowany (PL/EN, wysoka jakość)
`bge-m3`

#### Alternatywa (szybka, CPU-friendly)
`nomic-embed-text`

**Zasada:** jeden embedding dla wszystkich kolekcji.

---

### 3.2 LLM

- User / General: `qwen2.5:7b-instruct`
- IT / Code: `qwen2.5-coder:7b-instruct`
- Alternatywa: `llama3.1:8b-instruct`

---

## 4. Qdrant — kolekcje

- `docs_user`
- `docs_it`
- `code`

---

## 5. Payload / metadane

```yaml
source_type: doc | code | runbook | ticket
doc_id: stable_hash
path: path/to/file
title: section_or_symbol
section: markdown_section
symbol: function_or_class
line_start: int
line_end: int
tags: [feature, subsystem]
audience: user | it
version: optional
```

---

## 6. Ingestion — dokumenty

- MD, PDF, DOCX, XLSX, TXT
- Chunkowanie strukturalne
- Zakaz stałego chunkowania tokenowego

---

## 7. Ingestion — kod (2 warstwy)

### code_summary
- 1 rekord na plik
- opis odpowiedzialności

### code_chunk
- funkcje / klasy
- AST + zakresy linii

---

## 8. RAG Pipeline

1. Query rewriting (3–5 wariantów)
2. Retrieval z filtrami (user vs it)
3. Rerank (LLM-as-reranker)
4. Answer + Sources

---

## 9. Prompty — zasady

### User
- krótko
- checklisty
- brak kodu

### IT
- diagnoza → test → fix → rollback
- zawsze Sources

---

## 10. Ewaluacja

- 30 pytań (15 user / 15 IT)
- hit-rate źródeł
- citation compliance

---

## 11. Repo structure

```text
app/
data/
eval/
docker-compose.yml
```

---

## 12. Definition of Done

- system działa lokalnie
- odpowiedzi mają Sources
- pipeline jest deterministyczny
