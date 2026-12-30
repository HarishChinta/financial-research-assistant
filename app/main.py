from dotenv import load_dotenv
load_dotenv()

from collections.abc import Awaitable, Callable
from fastapi import FastAPI, HTTPException
from openai import APIConnectionError, APIStatusError, RateLimitError

from app.routes.analysis import router as analysis_router
from app.schemas.research import (
    MetricExplanationRequest,
    ResearchAnswer,
    ResearchQuestion,
)
from app.services.llm_service import (
    ask_financial_research,
    explain_metric,
)

app = FastAPI(
    title="Financial Research Assistant API",
    version="0.3.0",
    description="Structured Financial Research Assistant with Pydantic",
)

app.include_router(analysis_router)


async def _execute_research_call(service_call: Callable[[], Awaitable[str]]) -> ResearchAnswer:
    """Shared error-handling wrapper for text-based AI research endpoints."""
    try:
        answer = await service_call()
        return ResearchAnswer(answer=answer)

    except RuntimeError:
        raise HTTPException(
            status_code=503,
            detail="AI service is not configured or unavailable",
        )

    except RateLimitError:
        raise HTTPException(
            status_code=503,
            detail="AI service rate limit reached. Try again later.",
        )

    except APIConnectionError:
        raise HTTPException(
            status_code=503,
            detail="Could not connect to the AI service",
        )

    except APIStatusError:
        raise HTTPException(
            status_code=502,
            detail="The AI provider returned an error",
        )


@app.get("/health")
async def health_check():
    return {"status": "ok"}


@app.post("/research/ask", response_model=ResearchAnswer)
async def ask_research_question(payload: ResearchQuestion):
    return await _execute_research_call(
        lambda: ask_financial_research(payload.question)
    )


@app.post("/research/metric", response_model=ResearchAnswer)
async def metric_explanation(payload: MetricExplanationRequest):
    return await _execute_research_call(
        lambda: explain_metric(payload.metric)
    )
