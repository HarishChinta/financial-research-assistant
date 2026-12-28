# Financial Research Assistant API (Day 11)

A FastAPI backend service that answers general financial research questions using the OpenAI Python SDK (configured with Groq's OpenAI-compatible endpoint).

## Features
- **`POST /research/ask`**: Accepts a validated financial research question (`3–2000` characters) and returns a structured explanation.
- **`GET /health`**: Health-check endpoint.
- **Clean Architecture**: Separates Pydantic schemas (`app/schemas/`), LLM client logic (`app/services/`), and HTTP routing/error handling (`app/main.py`).
- **Mocked Test Suite**: Fast, offline `pytest` coverage for validation and provider error handling.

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

**Request (`POST /research/ask`):**
```json
{
  "question": "What is revenue growth, and why is it important when analyzing a company?"
}
```

**Response (`200 OK`):**
```json
{
  "answer": "Revenue growth measures the percentage increase in a company's top-line sales over a specific period..."
}
```

## Running Tests
```powershell
pytest -v
```
