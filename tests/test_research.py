from fastapi.testclient import TestClient
from openai import RateLimitError
import httpx

from app.main import app

client = TestClient(app)


def test_ask_research_success(monkeypatch):
    async def mock_ask(question: str) -> str:
        return "Revenue growth measures the percentage increase in top-line sales over a period."

    monkeypatch.setattr("app.main.ask_financial_research", mock_ask)

    response = client.post(
        "/research/ask",
        json={"question": "What is revenue growth, and why is it important?"},
    )

    assert response.status_code == 200
    assert "Revenue growth" in response.json()["answer"]


def test_ask_research_empty_question():
    response = client.post("/research/ask", json={"question": ""})
    assert response.status_code == 422


def test_ask_research_too_short():
    response = client.post("/research/ask", json={"question": "Hi"})
    assert response.status_code == 422


def test_ask_research_too_long():
    response = client.post("/research/ask", json={"question": "a" * 2001})
    assert response.status_code == 422


def test_ask_research_rate_limit(monkeypatch):
    async def mock_rate_limit(question: str) -> str:
        req = httpx.Request("POST", "https://api.groq.com/openai/v1")
        resp = httpx.Response(429, request=req)
        raise RateLimitError("Rate limit exceeded", response=resp, # type: ignore[arg-type]
                                body=None)

    monkeypatch.setattr("app.main.ask_financial_research", mock_rate_limit)

    response = client.post(
        "/research/ask",
        json={"question": "Explain free cash flow."},
    )

    assert response.status_code == 503
    assert "rate limit" in response.json()["detail"].lower()
