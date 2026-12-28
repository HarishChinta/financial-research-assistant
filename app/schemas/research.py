from pydantic import BaseModel, Field


class ResearchQuestion(BaseModel):
    question: str = Field(
        min_length=3,
        max_length=2000,
        description="Financial research question to ask the assistant.",
    )


class ResearchAnswer(BaseModel):
    answer: str
