# tests/test_analysis_api.py
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient
from app.main import app
from app.schemas.analysis import CompanyAnalysis, FinancialMetrics, InformationQuality

client = TestClient(app)


@patch("app.routes.analysis.analyze_company", new_callable=AsyncMock)
def test_company_analysis_endpoint_success(mock_analyze):
    mock_analyze.return_value = CompanyAnalysis(
        company="Example Technologies",
        reporting_period="2025-2026",
        information_quality=InformationQuality.PARTIAL,
        summary="Revenue increased by 20%.",
        financial_metrics=FinancialMetrics(revenue_growth=20.0),
        strengths=["20% revenue growth"],
        risks=["Missing profit metrics"],
        missing_information=["Net profit", "Equity"],
        assumptions=[],
        conclusion="Solid revenue growth with incomplete bottom-line visibility.",
    )

    response = client.post(
        "/research/company-analysis",
        json={
            "company": "Example Technologies",
            "context": "Revenue for 2025 was ₹500 crore. Revenue for 2026 was ₹600 crore.",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["company"] == "Example Technologies"
    assert data["financial_metrics"]["revenue_growth"] == 20.0
    assert data["financial_metrics"]["net_profit_margin"] is None


@patch("app.routes.analysis.analyze_company", new_callable=AsyncMock)
def test_company_analysis_endpoint_service_failure(mock_analyze):
    mock_analyze.side_effect = ValueError("Model refused request")

    response = client.post(
        "/research/company-analysis",
        json={
            "company": "Example Technologies",
            "context": "Revenue for 2025 was ₹500 crore. Revenue for 2026 was ₹600 crore.",
        },
    )
    assert response.status_code == 502
