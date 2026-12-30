# tests/test_analysis_schema.py
import pytest
from pydantic import ValidationError
from app.schemas.analysis import (
    CompanyAnalysis,
    CompanyAnalysisRequest,
    FinancialMetrics,
    InformationQuality,
)

from app.services.analysis_service import _build_strict_schema


def test_financial_metrics_accept_missing_values():
    metrics = FinancialMetrics(revenue_growth=None, net_profit_margin=None, return_on_equity=None)
    assert metrics.revenue_growth is None


def test_valid_company_analysis():
    analysis = CompanyAnalysis(
        company="Example Technologies",
        reporting_period="2025-2026",
        information_quality=InformationQuality.PARTIAL,
        summary="Revenue grew 20% YoY.",
        financial_metrics=FinancialMetrics(revenue_growth=20.0),
        strengths=["Strong top-line growth"],
        risks=["Missing profitability data"],
        missing_information=["Net profit", "Shareholder equity"],
        assumptions=["Currency is INR"],
        conclusion="Top-line growth is positive, but profitability cannot be assessed.",
    )
    assert analysis.financial_metrics.revenue_growth == 20.0


def test_company_analysis_requires_summary():
    with pytest.raises(ValidationError):
        CompanyAnalysis.model_validate({
            "company": "Example Technologies",
            "information_quality": InformationQuality.INSUFFICIENT,
            "financial_metrics": {
                "revenue_growth": 20.0,
                "net_profit_margin": None,
                "return_on_equity": None,
            },
            "strengths": [],
            "risks": [],
            "missing_information": ["All financials"],
            "assumptions": [],
            "conclusion": "Insufficient information.",
            # "summary" intentionally omitted—no red squiggly in VS Code!
        })



def test_partial_quality_requires_missing_info():
    with pytest.raises(ValidationError):
        CompanyAnalysis(
            company="Example Technologies",
            information_quality=InformationQuality.PARTIAL,
            summary="Summary",
            financial_metrics=FinancialMetrics(),
            strengths=[],
            risks=[],
            missing_information=[],  # Should fail custom model_validator
            assumptions=[],
            conclusion="Conclusion",
        )


def test_request_validation():
    with pytest.raises(ValidationError):
        CompanyAnalysisRequest(company="", context="Too short")


def test_build_strict_schema_inlines_nested_models():
    schema = _build_strict_schema(CompanyAnalysis)

    assert "$defs" not in schema
    assert schema["additionalProperties"] is False
    assert set(schema["required"]) == set(schema["properties"].keys())

    metrics_schema = schema["properties"]["financial_metrics"]
    assert metrics_schema["type"] == "object"
    assert metrics_schema["additionalProperties"] is False
    assert set(metrics_schema["required"]) == {
        "revenue_growth",
        "net_profit_margin",
        "return_on_equity",
    }
