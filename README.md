# Financial Research Assistant API

A FastAPI backend service that answers financial research questions, analyzes user-supplied company data, and explains financial metrics using modular, safety-hardened prompt templates via the OpenAI Python SDK (configured with Groq's OpenAI-compatible endpoint).

## Features
- **`POST /research/ask`**: Answers general financial research and conceptual questions (`3–2000` characters) using `GENERAL_RESEARCH_PROMPT`.
- **`POST /research/company-analysis`**: Analyzes a company strictly grounded in user-supplied financial context (`company` + `context`) without fabricating external data, using `COMPANY_ANALYSIS_PROMPT`.
- **`POST /research/metric`**: Explains financial metrics and ratios using few-shot prompting (`METRIC_EXPLANATION_PROMPT`), including formulas, interpretations, limitations, and numerical examples.
- **`GET /health`**: Health-check endpoint.
- **Modular Prompt Engineering & Guardrails (`app/prompts/`)**:
  - Shared `FINANCIAL_RESEARCH_SYSTEM_PROMPT` enforcing anti-hallucination rules, currency/unit consistency (`₹ crore` vs. `USD`), and explicit step-by-step math.
  - Built-in guardrails refusing stock price predictions, live market data lookups, personalized buy/sell advice, and flagging contradictory or incomplete numbers.
- **Clean Architecture**: Separates prompt templates (`app/prompts/`), Pydantic `StringConstraints` schemas (`app/schemas/`), shared singleton LLM client logic (`app/services/`), and HTTP routing/error handling (`app/main.py`).
- **Prompt Evaluation & Offline Test Suite**: Includes a 10-case prompt evaluation suite (`experiments/prompt_evaluation.md`) and mocked `pytest` unit tests (`tests/`) that run without spending API tokens.

## Project Structure
```text
financial-research-assistant/
├── app/
│   ├── main.py                  # FastAPI routes and shared error handling
│   ├── config.py                # Environment configuration
│   ├── prompts/
│   │   ├── __init__.py
│   │   └── research_prompts.py  # System prompt, task templates, and guardrails
│   ├── schemas/
│   │   └── research.py          # Pydantic request/response models
│   └── services/
│       └── llm_service.py       # Singleton LLM client and prompt execution
├── experiments/
│   ├── run_eval.py              # 10-question evaluation runner (httpx)
│   └── prompt_evaluation.md     # Scored evaluation results & observations
├── tests/
│   ├── test_research.py         # API error-handling & baseline tests
│   └── test_research_prompts.py # Prompt selection & schema validation tests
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
   Copy `.env.example` to `.env` and add your API key:
   ```powershell
   copy .env.example .env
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

### 2. Context-Grounded Company Analysis (`POST /research/company-analysis`)
**Request:**
```json
{
  "company": "Example Technologies",
  "context": "Revenue increased from ₹500 crore to ₹600 crore."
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

1. **Run offline unit tests (`0` API tokens used):**
   ```powershell
   pytest -v
   ```

2. **Run the 10-case prompt evaluation suite (with the FastAPI server running in another terminal):**
   ```powershell
   python experiments/run_eval.py
   ```
