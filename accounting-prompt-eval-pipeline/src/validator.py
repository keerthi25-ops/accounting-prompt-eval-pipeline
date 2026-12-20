import json
import re
from datetime import datetime
from typing import Any

ALLOWED_GL_CATEGORIES = {
    "Software & SaaS",
    "Travel & Lodging",
    "Professional Services",
    "Office Supplies",
    "Utilities & Telecom",
    "Unclassified",
}

ALLOWED_CURRENCIES = {"USD", "INR", "EUR", "GBP"}

REQUIRED_FIELDS = {
    "vendor_name",
    "invoice_number",
    "invoice_date",
    "currency",
    "gl_category",
    "subtotal",
    "tax",
    "total",
}


def validate_extraction(raw_output: str, strict_json: bool = True) -> dict[str, Any]:
    """Validate raw LLM output against accounting schema and math rules."""
    errors: list[str] = []
    cleaned = raw_output.strip()

    # Check if model wrapped JSON in markdown fences
    if cleaned.startswith("```"):
        errors.append("markdown_wrapped_json")
        if strict_json:
            return {"passed": False, "errors": errors, "parsed": None}
        cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", cleaned, flags=re.DOTALL).strip()

    try:
        parsed = json.loads(cleaned)
    except json.JSONDecodeError:
        errors.append("json_parse_error")
        return {"passed": False, "errors": errors, "parsed": None}

    if not isinstance(parsed, dict):
        errors.append("invalid_root_type")
        return {"passed": False, "errors": errors, "parsed": None}

    # 1. Required fields check
    missing = sorted(REQUIRED_FIELDS - set(parsed.keys()))
    if missing:
        errors.append(f"missing_fields:{','.join(missing)}")

    # 2. ISO date check (allow null only when explicitly absent)
    inv_date = parsed.get("invoice_date")
    if inv_date is not None:
        try:
            datetime.strptime(str(inv_date), "%Y-%m-%d")
        except ValueError:
            errors.append("invalid_date_format")

    # 3. Currency and GL category enum checks
    if parsed.get("currency") not in ALLOWED_CURRENCIES:
        errors.append("invalid_currency")

    if parsed.get("gl_category") not in ALLOWED_GL_CATEGORIES:
        errors.append("invalid_gl_category")

    # 4. Numeric & accounting arithmetic reconciliation: subtotal + tax == total
    subtotal = parsed.get("subtotal")
    tax = parsed.get("tax")
    total = parsed.get("total")

    nums = (subtotal, tax, total)
    if not all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in nums):
        errors.append("non_numeric_amount")
    else:
        if subtotal < 0 or tax < 0 or total <= 0:
            errors.append("invalid_amount_range")
        if abs((subtotal + tax) - total) > 0.01:
            errors.append("tax_math_mismatch")

    return {
        "passed": len(errors) == 0,
        "errors": errors,
        "parsed": parsed,
    }