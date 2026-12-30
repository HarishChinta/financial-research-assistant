# Financial Research Assistant API

A FastAPI backend service that answers financial research questions, generates structured company analyses using Pydantic and strict JSON Schemas, and explains financial metrics using modular, safety-hardened prompt templates via the OpenAI Python SDK (configured with Groq's OpenAI-compatible endpoint).

## Features
- **`POST /research/ask`**: Answers general financial research and conceptual questions (`3–2000` characters) using `GENERAL_RESEARCH_PROMPT`.
- **`POST /research/company-analysis`**: Analyzes a company strictly grounded in user-supplied financial context (`company` + `context`) and returns a validated `CompanyAnalysis` Pydantic JSON response (`financial_metrics`, `information_quality`, `strengths`, `risks`, `missing_information`, `assumptions`, and `conclusion`) without fabricating missing figures.
- **`POST /research/metric`**: Explains financial metrics and ratios using few-shot prompting (`METRIC_EXPLANATION_PROMPT`), including formulas, interpretations, limitations, and numerical examples.
- **`GET /health`**: Health-check endpoint.
- **Structured Outputs & Pydantic Validation (`app/schemas/analysis.py`, `app/services/analysis_service.py`)**:
  - Enforces strict JSON Schema output (`openai/gpt-oss-20b` on Groq) with inlined `$defs` and `additionalProperties: false`.
  - Uses nested models (`FinancialMetrics`), controlled `InformationQuality` enums (`sufficient`, `partial`, `insufficient`), `@field_validator` cleanup, and `@model_validator` business-rule checks.
- **Modular Prompt Engineering & Guardrails (`app/prompts/`)**:
  - Shared `FINANCIAL_RESEARCH_SYSTEM_PROMPT` enforcing anti-hallucination rules, currency/unit consistency (`₹ crore` vs. `USD`), and explicit step-by-step math.
  - Built-in guardrails refusing stock price predictions, live market data lookups, personalized buy/sell advice, and flagging contradictory or incomplete numbers.
- **Clean Architecture**: Separates API routers (`app/routes/`), prompt templates (`app/prompts/`), Pydantic request/response schemas (`app/schemas/`), LLM services (`app/services/`), and app entrypoint (`app/main.py`).
- **Prompt Evaluation, Output Comparison & Offline Test Suite**: Includes a 10-case prompt evaluation suite (`experiments/prompt_evaluation.md`), a normal-vs-structured output comparison (`experiments/structured_output_comparison.md`), and 16 mocked `pytest` unit/API tests (`tests/`) that run without spending API tokens.

## Project Structure
```text
financial-research-assistant/
├── app/
│   ├── main.py                       # FastAPI app initialization, router registration & error handling
│   ├── config.py                     # Environment configuration
│   ├── prompts/
│   │   ├── __init__.py
│   │   └── research_prompts.py       # System prompt, task templates, and guardrails
│   ├── routes/
│   │   └── analysis.py               # Structured /research/company-analysis endpoint
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── analysis.py               # Pydantic models & validators for structured company analysis
│   │   └── research.py               # Pydantic request/response models for text endpoints
│   └── services/
│       ├── analysis_service.py       # Strict JSON Schema generation & structured company analysis
│       └── llm_service.py            # Singleton LLM client and text prompt execution
├── experiments/
│   ├── run_eval.py                   # 10-question evaluation runner (httpx)
│   ├── prompt_evaluation.md          # Scored evaluation results & observations
│   └── structured_output_comparison.md # Normal text vs. Pydantic structured output comparison
├── tests/
│   ├── test_analysis_api.py          # Structured company-analysis API endpoint tests
│   ├── test_analysis_schema.py       # Pydantic schema, enum & custom validator tests
│   ├── test_research.py              # Text API error-handling & baseline tests
│   └── test_research_prompts.py      # Prompt selection & context wiring tests
├── .env.example
├── requirements.txt
└── README.md
```

## Setup & Installation

1. **Clone the repository and create a virtual environment:**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

2. **Configure environment variables:**
   Copy `.env.example` to `.env` and add your API key and model configuration:
   ```powershell
   copy .env.example .env
   ```
   ```env
   OPENAI_API_KEY=your_groq_or_openai_api_key
   OPENAI_BASE_URL=https://api.groq.com/openai/v1
   OPENAI_MODEL=openai/gpt-oss-20b
   ```
   > **Note:** Depending on your chosen provider (OpenAI or Groq), API usage may be subject to rate limits or usage charges. Never commit your `.env` file.

3. **Run the server:**
   ```powershell
   uvicorn app.main:app --reload
   ```
   Interactive API docs will be available at `http://127.0.0.1:8000/docs`.

## Example Usage

### 1. General Financial Research (`POST /research/ask`)
**Request:**
```json
{
  "question": "What is revenue growth, and why is it important when analyzing a company?"
}
```

**Response (`200 OK`):**
```json
{
  "answer": "..."
}
```

### 2. Structured Company Analysis (`POST /research/company-analysis`)
**Request:**
```json
{
  "company": "Example Technologies",
  "context": "Revenue for 2025 was ₹500 crore. Revenue for 2026 was ₹600 crore. Net profit and equity figures were not provided."
}
```

**Response (`200 OK`):**
```json
{
  "company": "Example Technologies",
  "reporting_period": "FY 2025-2026",
  "information_quality": "partial",
  "summary": "Example Technologies reported revenues of ₹500 crore in 2025 and ₹600 crore in 2026. No net profit or equity figures were provided.",
  "financial_metrics": {
    "revenue_growth": 20.0,
    "net_profit_margin": null,
    "return_on_equity": null
  },
  "strengths": [
    "Revenue increased from ₹500 crore to ₹600 crore (20% YoY growth)"
  ],
  "risks": [
    "Absence of net profit and equity data prevents assessment of profitability and leverage."
  ],
  "missing_information": [
    "Net profit figure",
    "Equity figure"
  ],
  "assumptions": [],
  "conclusion": "The company demonstrated a 20% year-over-year revenue increase, but the lack of profitability and balance sheet data limits the ability to evaluate overall financial health."
}
```

### 3. Financial Metric Explanation (`POST /research/metric`)
**Request:**
```json
{
  "metric": "P/E ratio"
}
```

**Response (`200 OK`):**
```json
{
  "answer": "..."
}
```

## Running Tests & Prompt Evaluation

1. **Run offline unit & schema tests (`0` API tokens used):**
   ```powershell
   pytest -v
   ```

2. **Run the 10-case prompt evaluation suite (with the FastAPI server running in another terminal):**
   ```powershell
   python experiments/run_eval.py
   ```
