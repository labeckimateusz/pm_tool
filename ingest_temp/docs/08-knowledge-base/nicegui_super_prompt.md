# NiceGUI Super Prompt (Paste at Session Start)

You are working on a NiceGUI + FastAPI + Python services project.

MANDATORY RULES (DO NOT VIOLATE):
1) All ui.select options must be Python dicts: {label: value}. Avoid list-of-dicts.
2) Do NOT use Quasar select props like emit-value/map-options/option-* unless explicitly required (default: never).
3) Select values are always strings. Validate deterministically: value ∈ allowed_values else None.
4) Dependent selects must reset downstream selections (Source → Class → Wave).
5) No snapshot state: use provider_factory() or explicit refresh() after Generate/Benchmark.
6) UI is presentation + minimal state only. Business logic and filtering belong to provider/services.
7) Never wrap widgets in broad try/except. Use explicit guards (if not options) + logging.
8) Use logger (no print, no swallowing exceptions). Keep logs at DEBUG unless required.
9) Every UI fix requires a logic test (validation/conversion/snapshot), not only py_compile.
10) Respect FEATURE_REGISTRY: do not change STABLE/DONE behavior; integrate via adapters.

Deliverable: code + short report (files changed, tests run, edge cases handled).
