from unittest.mock import AsyncMock, MagicMock, patch
from fastapi.testclient import TestClient

from app.main import app  # Change to `from main import app` if main.py is in your root folder
from app.prompts import (
    COMPANY_ANALYSIS_PROMPT,
    GENERAL_RESEARCH_PROMPT,
    METRIC_EXPLANATION_PROMPT,
)

client = TestClient(app)


def _mock_llm_response(text: str) -> MagicMock:
    """Helper to build a fake OpenAI Responses API return object."""
    mock_resp = MagicMock()
    mock_resp.output_text = text
    return mock_resp


@patch("app.services.llm_service.get_llm_client")
def test_ask_endpoint_uses_general_research_prompt(mock_get_client):
    mock_client = MagicMock()
    mock_client.responses.create = AsyncMock(
        return_value=_mock_llm_response("Revenue growth measures the percentage increase in sales.")
    )
    mock_get_client.return_value = mock_client

    response = client.post("/research/ask", json={"question": "Explain revenue growth."})

    assert response.status_code == 200
    assert "Revenue growth" in response.json()["answer"]

    # Verify the exact prompt template and input were sent
    call_kwargs = mock_client.responses.create.call_args.kwargs
    assert call_kwargs["instructions"] == GENERAL_RESEARCH_PROMPT
    assert call_kwargs["input"] == "Explain revenue growth."


import json

@patch("app.services.analysis_service.get_llm_client")
def test_company_analysis_endpoint_uses_company_prompt_and_context(mock_get_client):
    mock_structured_output = json.dumps({
        "company": "Example Technologies",
        "reporting_period": None,
        "information_quality": "partial",
        "summary": "Revenue grew by 20% from ₹500 crore to ₹600 crore.",
        "financial_metrics": {
            "revenue_growth": 20.0,
            "net_profit_margin": None,
            "return_on_equity": None,
        },
        "strengths": ["Revenue increased by 20%"],
        "risks": ["Missing profit metrics"],
        "missing_information": ["Net profit", "Return on equity"],
        "assumptions": [],
        "conclusion": "Top-line revenue grew 20%, though profitability data is missing.",
    })

    mock_client = MagicMock()
    mock_client.responses.create = AsyncMock(
        return_value=_mock_llm_response(mock_structured_output)
    )
    mock_get_client.return_value = mock_client

    payload = {
        "company": "Example Technologies",
        "context": "Revenue increased from ₹500 crore to ₹600 crore.",
    }
    response = client.post("/research/company-analysis", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert data["company"] == "Example Technologies"
    assert data["financial_metrics"]["revenue_growth"] == 20.0
    assert "20%" in data["summary"]

    # Verify COMPANY_ANALYSIS_PROMPT and user-supplied context were passed
    call_kwargs = mock_client.responses.create.call_args.kwargs
    assert call_kwargs["instructions"] == COMPANY_ANALYSIS_PROMPT
    assert "Example Technologies" in call_kwargs["input"]
    assert "₹500 crore to ₹600 crore" in call_kwargs["input"]



@patch("app.services.llm_service.get_llm_client")
def test_metric_endpoint_uses_metric_explanation_prompt(mock_get_client):
    mock_client = MagicMock()
    mock_client.responses.create = AsyncMock(
        return_value=_mock_llm_response("Gross Profit Margin measures direct production efficiency.")
    )
    mock_get_client.return_value = mock_client

    response = client.post("/research/metric", json={"metric": "Gross Profit Margin"})

    assert response.status_code == 200
    call_kwargs = mock_client.responses.create.call_args.kwargs
    assert call_kwargs["instructions"] == METRIC_EXPLANATION_PROMPT
    assert "Gross Profit Margin" in call_kwargs["input"]


def test_company_analysis_rejects_short_or_blank_context():
    response = client.post(
        "/research/company-analysis",
        json={"company": "Example Technologies", "context": "   short   "},
    )
    assert response.status_code == 422
