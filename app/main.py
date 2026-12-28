from fastapi import FastAPI, HTTPException
from openai import APIConnectionError, APIStatusError, RateLimitError

from app.schemas.research import ResearchAnswer, ResearchQuestion
from app.services.llm_service import ask_financial_research

app = FastAPI(
    title="Financial Research Assistant API",
    version="0.1.0",
    description="Day 11 LLM-powered Financial Research Assistant",
)


@app.get("/health")
async def health_check():
    return {"status": "ok"}


@app.post("/research/ask", response_model=ResearchAnswer)
async def ask_research_question(payload: ResearchQuestion):
    try:
        answer = await ask_financial_research(payload.question)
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
