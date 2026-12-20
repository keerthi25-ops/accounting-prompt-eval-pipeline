# Accounting Invoice Prompt Evaluation & Validation Pipeline

A Python automation and prompt-testing framework built for finance and accounting workflows. It benchmarks versioned LLM prompts (`v1_baseline` vs `v2_structured_fewshot`) across global invoice edge cases, validates every extracted JSON payload against strict General Ledger (GL) schema and arithmetic rules (`subtotal + tax == total`), logs root-cause error codes, and documents fixes in a troubleshooting runbook.

## Key Capabilities
- **Versioned Prompt Engineering (`prompts/`):** Compares an unconstrained baseline prompt against a structured, few-shot prompt with strict GL enums, ISO date rules, anti-hallucination `null` rules, and arithmetic invariants.
- **Deterministic Python Validation (`src/validator.py`):** Catches markdown-wrapped JSON, missing fields, non-ISO dates, invalid currencies/GL codes, and tax arithmetic mismatches before ERP ingestion.
- **Automated Benchmarking & Root-Cause Reporting (`src/evaluate_prompts.py`):** Evaluates 6 global invoice scenarios (US SaaS, Indian GST, zero-tax travel, missing invoice ID, discounted supplies, ambiguous vendor) and writes `reports/eval_report.json`.
- **Troubleshooting Runbook (`TROUBLESHOOTING.md`) & Regression Tests (`tests/test_validator.py`):** Documents every failure mode, prompt fix, and Python guardrail backed by `pytest`.

## Benchmark Results (v1 vs v2)
| Prompt Version | Passed Cases | Pass Rate | Root-Cause Failures Caught |
| :--- | :---: | :---: | :--- |
| `v1_baseline` | 1 / 6 | **16.7%** | `markdown_wrapped_json` (1), `invalid_date_format` (1), `invalid_gl_category` (2), `missing_fields:currency` (1), `tax_math_mismatch` (1) |
| `v2_structured_fewshot` | 6 / 6 | **100.0%** | None (all schema, GL enum, and math checks passed) |

## How to Run
```bash
python src/evaluate_prompts.py
python -m pytest -v