from typing import Annotated
from pydantic import BaseModel, Field, StringConstraints


class ResearchQuestion(BaseModel):
    question: Annotated[
        str,
        StringConstraints(min_length=3, max_length=2000, strip_whitespace=True),
    ] = Field(
        description="Financial research question to ask the assistant.",
    )


class CompanyAnalysisRequest(BaseModel):
    company: Annotated[
        str,
        StringConstraints(min_length=1, max_length=200, strip_whitespace=True),
    ] = Field(
        description="Name of the company being analyzed.",
    )
    context: Annotated[
        str,
        StringConstraints(min_length=10, max_length=10000, strip_whitespace=True),
    ] = Field(
        description="User-supplied financial text or figures.",
    )


class MetricExplanationRequest(BaseModel):
    metric: Annotated[
        str,
        StringConstraints(min_length=2, max_length=200, strip_whitespace=True),
    ] = Field(
        description="Financial ratio or metric to explain.",
    )


class ResearchAnswer(BaseModel):
    answer: Annotated[
        str,
        StringConstraints(min_length=1, strip_whitespace=True),
    ] = Field(
        description="The assistant's answer to the financial research question.",
    )


class ResearchResponse(BaseModel):
    task_type: Annotated[
        str,
        StringConstraints(min_length=1, strip_whitespace=True),
    ] = Field(
        description="Type of financial research task.",
    )
    answer: Annotated[
        str,
        StringConstraints(min_length=1, strip_whitespace=True),
    ] = Field(
        description="The assistant's answer.",
    )
