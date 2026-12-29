from openai import AsyncOpenAI
from app.config import settings
from app.prompts import (
    GENERAL_RESEARCH_PROMPT,
    COMPANY_ANALYSIS_PROMPT,
    METRIC_EXPLANATION_PROMPT,
)

_client: AsyncOpenAI | None = None


def get_llm_client() -> AsyncOpenAI:
    global _client

    if _client is None:
        if not settings.OPENAI_API_KEY:
            raise RuntimeError("OPENAI_API_KEY is not configured")

        _client = AsyncOpenAI(
            api_key=settings.OPENAI_API_KEY,
            base_url=settings.OPENAI_BASE_URL,
            timeout=30.0,
            max_retries=2,
        )

    return _client


async def _run_research_prompt(instructions: str, user_input: str) -> str:
    """Shared helper to execute a prompt template using the singleton LLM client."""
    client = get_llm_client()

    response = await client.responses.create(
        model=settings.OPENAI_MODEL,
        instructions=instructions,
        input=user_input,
    )

    answer = response.output_text

    if not answer:
        raise RuntimeError("The AI provider returned an empty response")

    return answer


async def ask_financial_research(question: str) -> str:
    """General financial research concepts and educational questions."""
    return await _run_research_prompt(
        instructions=GENERAL_RESEARCH_PROMPT,
        user_input=question,
    )


async def analyze_company(company: str, context: str) -> str:
    """Context-grounded company analysis using only user-supplied information."""
    formatted_input = (
        f"Company Name: {company.strip()}\n\n"
        f"Supplied Financial Context:\n{context.strip()}"
    )
    return await _run_research_prompt(
        instructions=COMPANY_ANALYSIS_PROMPT,
        user_input=formatted_input,
    )


async def explain_metric(metric: str) -> str:
    """Structured explanation of a financial metric or ratio."""
    return await _run_research_prompt(
        instructions=METRIC_EXPLANATION_PROMPT,
        user_input=f"Explain the financial metric: {metric.strip()}",
    )
