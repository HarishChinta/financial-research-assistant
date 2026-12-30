from fastapi import APIRouter, HTTPException
from openai import APIConnectionError, APIStatusError, RateLimitError

from app.schemas.analysis import CompanyAnalysis, CompanyAnalysisRequest
from app.services.analysis_service import analyze_company

router = APIRouter(
    prefix="/research",
    tags=["Financial Research"],
)


@router.post("/company-analysis", response_model=CompanyAnalysis)
async def company_analysis(payload: CompanyAnalysisRequest):
    try:
        return await analyze_company(
            company=payload.company,
            context=payload.context,
        )
    except ValueError as exc:
        raise HTTPException(status_code=502, detail=str(exc))
    except RateLimitError:
        raise HTTPException(status_code=429, detail="OpenAI API rate limit exceeded. Try again shortly.")
    except APIConnectionError:
        raise HTTPException(status_code=503, detail="Unable to reach OpenAI API.")
    except APIStatusError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Upstream AI provider error ({exc.status_code}): {exc.message}",
        )