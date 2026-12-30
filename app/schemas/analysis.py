from enum import Enum
from typing import Self
from pydantic import BaseModel, Field, field_validator, model_validator


class InformationQuality(str, Enum):
    SUFFICIENT = "sufficient"
    PARTIAL = "partial"
    INSUFFICIENT = "insufficient"


class FinancialMetrics(BaseModel):
    revenue_growth: float | None = Field(
        default=None,
        description="Revenue growth percentage, if supplied data permits calculation.",
    )
    net_profit_margin: float | None = Field(
        default=None,
        description="Net profit margin percentage, if available.",
    )
    return_on_equity: float | None = Field(
        default=None,
        description="Return on equity percentage, if available.",
    )


class CompanyAnalysis(BaseModel):
    company: str = Field(description="Name of the company being analyzed.")
    reporting_period: str | None = Field(
        default=None,
        description="The financial reporting period covered (e.g., 'FY 2025-2026', 'Q3 2025'), or null if unknown.",
    )
    information_quality: InformationQuality = Field(
        description="Assessment of whether the supplied context was sufficient, partial, or insufficient."
    )
    summary: str = Field(
        min_length=1,
        description="A concise summary of the supplied information.",
    )
    financial_metrics: FinancialMetrics
    strengths: list[str] = Field(description="Key financial strengths identified from the context.")
    risks: list[str] = Field(description="Key financial risks or data gaps identified.")
    missing_information: list[str] = Field(
        description="Specific financial figures or metrics not provided in the context."
    )
    assumptions: list[str] = Field(
        description="Any assumptions made while interpreting the supplied numbers."
    )
    conclusion: str = Field(description="A balanced conclusion based strictly on the supplied information.")

    @field_validator("strengths", "risks", "missing_information", "assumptions", mode="after")
    @classmethod
    def clean_list_items(cls, items: list[str]) -> list[str]:
        return [item.strip() for item in items if item.strip()]

    @model_validator(mode="after")
    def check_missing_info_consistency(self) -> Self:
        # Business rule: if quality is insufficient or partial, missing_information shouldn't be empty
        if self.information_quality in {InformationQuality.PARTIAL, InformationQuality.INSUFFICIENT}:
            if not self.missing_information:
                raise ValueError(
                    "missing_information must list at least one item when information_quality is partial or insufficient."
                )
        return self


class CompanyAnalysisRequest(BaseModel):
    company: str = Field(min_length=1, max_length=150)
    context: str = Field(min_length=20, max_length=10000)
