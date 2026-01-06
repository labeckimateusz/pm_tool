# Session Report: AI Assistant Troubleshooting (2025-12-27)

## Summary
- User reported AI Assistant not answering in user mode and required response time under ~15s.
- Chat send handler fixed earlier; responses still slow/hanging due to model/runtime behavior.
- An attempted fix used hardcoded query expansion; user rejected this approach.

## Observations
- User prompt: "możesz podać gdzie ustawię wagę dla fali ?"
- Ollama `/api/chat` shows slow responses and aborted completions when the client closes the connection.
- Default user model in config was `qwen3:4b`, which appears slow for this short user prompt.
- The AI assistant prompt uses strict "use only context" with docs retrieval; retrieval may not prioritize the correct spec.

## Actions Taken During Session
- Implemented async send handler for chat input/button (NiceGUI).
- Moved config files into `/config` and updated paths across code/doc (separate change, already pushed).
- Attempted hardcoded query expansion for user mode (rejected by user).
- Attempted to switch user model to a faster model inside container only (not committed to repo).

## Why Current Behavior Fails
- User-mode model `qwen3:4b` is slow for interactive UI use, and can exceed 15s.
- Query lacks explicit keywords for "wave weight," so retrieval can return unrelated docs.
- The prompt enforces strict doc-only answers; if retrieval misses the correct spec, the output is wrong or irrelevant.

## What Claude Code Should Do (Required Fixes)
1. Remove the hardcoded user query expansion from `app/services/ai_service.py`.
2. Implement a **lightweight, model-based translation/rewrite step** for user mode:
   - Translate Polish to English or produce bilingual query for retrieval.
   - No hardcoded keyword rules; use a fast LLM or a deterministic rewrite method.
3. Enforce **response time budget** for user mode:
   - Use a faster user model by default (e.g., `qwen2.5-coder:3b-instruct` or similar).
   - Apply a strict request timeout (<= 15s) for user mode in `AIService._get_llm()` or in `ask()`.
4. Ensure retrieval uses the rewritten query but **response text** follows original user language.
5. Add a single, clear doc reference for wave weight configuration:
   - The answer should point to the Wave Planning configuration in the UI and the file:
     `config/optimization_config.json` (B2C/B2B `max_weight_kg`).
6. Update documentation (cascade):
   - `FEATURE_REGISTRY_INPROGRESS.md` (FEAT-022 last modified + behavior).
   - `docs/02-specifications/features/FEAT-022-ai-assistant.md` (change log + retrieval pipeline note).
   - `PROJECT_INDEX.md` if new helper files are added.

## Files Touched This Session (Not Final Fix)
- `app/ui/pages/chat_page.py` (send handler fix, already pushed).
- `app/services/ai_service.py` (temporary hardcoded query expansion; should be removed).
- `config/ai_assistant_config.json` (model change applied in container only; not committed).

## Acceptance Criteria
- User prompt returns an answer in <15s in user mode.
- No hardcoded keyword expansion.
- Response points to where to set wave weight in UI and references `config/optimization_config.json`.
- No IT-mode retrieval used for user mode.
