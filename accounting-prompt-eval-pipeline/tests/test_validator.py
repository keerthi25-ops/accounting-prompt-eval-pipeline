from src.validator import validate_extraction
from src.evaluate_prompts import evaluate_version


def test_valid_accounting_json_passes():
    sample = (
        '{"vendor_name": "DataFlow Inc", "invoice_number": "INV-1", '
        '"invoice_date": "2026-11-05", "currency": "USD", '
        '"gl_category": "Software & SaaS", "subtotal": 100.0, "tax": 18.0, "total": 118.0}'
    )
    result = validate_extraction(sample)
    assert result["passed"] is True
    assert result["errors"] == []


def test_detects_tax_math_mismatch_and_invalid_gl():
    sample = (
        '{"vendor_name": "PaperWorks", "invoice_number": "OFF-1", '
        '"invoice_date": "2026-12-02", "currency": "USD", '
        '"gl_category": "Stationery", "subtotal": 200.0, "tax": 18.0, "total": 198.0}'
    )
    result = validate_extraction(sample)
    assert result["passed"] is False
    assert "invalid_gl_category" in result["errors"]
    assert "tax_math_mismatch" in result["errors"]


def test_flags_markdown_fences_in_strict_mode():
    wrapped = '```json\n{"vendor_name": "A"}\n```'
    result = validate_extraction(wrapped, strict_json=True)
    assert result["passed"] is False
    assert "markdown_wrapped_json" in result["errors"]


def test_v2_prompt_outperforms_v1_baseline():
    v1 = evaluate_version("v1_baseline")
    v2 = evaluate_version("v2_structured_fewshot")
    assert v2["pass_rate_pct"] > v1["pass_rate_pct"]
    assert v2["pass_rate_pct"] == 100.0