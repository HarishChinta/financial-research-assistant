# Structured Output vs. Normal Text Output Comparison

## Test Input
- **Company:** Example Technologies
- **Context:** Revenue for 2025 was ₹500 crore. Revenue for 2026 was ₹600 crore. Net profit and equity figures were not provided.

## Comparison Summary

| Evaluation Criteria | Normal Text Output (Day 12) | Structured Output (`json_schema` + Pydantic, Day 13) |
| :--- | :--- | :--- |
| **Predictable Fields** | Free-form Markdown prose; headings and section formatting vary across runs. | Guaranteed JSON keys (`company`, `reporting_period`, `information_quality`, `summary`, `financial_metrics`, `strengths`, `risks`, `missing_information`, `assumptions`, `conclusion`). |
| **Missing Values** | Mentioned inconsistently inside paragraphs (hard to parse reliably). | Explicitly returned as `null` (`None` in Python) and enumerated in `missing_information`. |
| **Python Processing** | Requires fragile regex or string parsing to extract metrics. | Directly accessible as typed attributes (`analysis.financial_metrics.revenue_growth`). |
| **Schema Adherence** | No structural guarantee. | Enforced by Groq strict `json_schema` + Pydantic `@field_validator` and `@model_validator` rules. |
| **Financial Accuracy** | Must still be verified independently. | Must still be verified independently (LLM arithmetic is not deterministic). |

## Key Takeaway
Structured Outputs turn LLM responses into reliable software interfaces rather than unpredictable text blobs, while keeping deterministic math verification as a separate responsibility (to be addressed with Function Calling).
