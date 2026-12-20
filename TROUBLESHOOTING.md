# Troubleshooting & Root-Cause Analysis Guide

This runbook documents recurring failure modes found while automating invoice extraction with LLMs and the exact prompt + Python guardrails applied to resolve them.

| Error Code | Root Cause | Prompt Fix (`v2_structured_fewshot.txt`) | Python Guardrail (`src/validator.py`) |
| :--- | :--- | :--- | :--- |
| `markdown_wrapped_json` | Baseline prompt allowed conversational formatting (` ```json ` fences), breaking strict downstream JSON parsers. | Added explicit rule: *"Output raw JSON only—no fences and no extra keys"* plus a raw-JSON few-shot example. | Detects leading backticks and flags in strict mode (optional auto-strip mode available for legacy logs). |
| `invalid_date_format` | Global invoices mix `DD/MM/YYYY`, `DD-Mon-YYYY`, and `MM/DD/YYYY`. | Enforced ISO `YYYY-MM-DD` output rule in schema and example. | Parses `invoice_date` via `datetime.strptime(..., "%Y-%m-%d")`. |
| `invalid_gl_category` | Free-text prompts invent ad-hoc labels (`"Internet"`, `"Consulting"`) that fail ERP General Ledger posting. | Restricted output to an explicit enum of 6 GL categories plus `"Unclassified"` fallback. | Validates `gl_category` against `ALLOWED_GL_CATEGORIES`. |
| `missing_fields` / Hallucinated `"N/A"` | Unconstrained prompts drop currency or invent placeholder strings when invoice IDs are absent. | Required all 8 keys and instructed `null` instead of guessing missing IDs. | Verifies `REQUIRED_FIELDS` set difference before downstream load. |
| `tax_math_mismatch` | Model copied gross pre-discount amount (`200.0`) instead of net subtotal (`180.0`), causing `subtotal + tax != total`. | Added explicit arithmetic invariant rule (`subtotal + tax == total` within `0.01`). | Deterministic reconciliation check `abs((subtotal + tax) - total) <= 0.01`. |

## Triage Steps When an Automation Run Fails
1. Inspect `reports/eval_report.json` to separate **prompt drift** (schema/GL errors) from **source document anomalies** (corrupt OCR/text).
2. Add the failing invoice as a new regression case in `BENCHMARK_CASES` before editing the prompt.
3. Refine `prompts/v2_structured_fewshot.txt`, re-run `python src/evaluate_prompts.py`, and confirm `python -m pytest -v` passes with zero regressions.