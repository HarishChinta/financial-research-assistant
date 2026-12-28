from openai import AsyncOpenAI
from app.config import settings

_client: AsyncOpenAI | None = None

FINANCIAL_RESEARCH_INSTRUCTIONS = (
    "You are a helpful financial research assistant. "
    "Explain financial concepts clearly, accurately, and concisely. "
    "Distinguish established financial principles from assumptions, and state clearly if you are uncertain."
)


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


async def ask_financial_research(question: str) -> str:
    client = get_llm_client()

    response = await client.responses.create(
        model=settings.OPENAI_MODEL,
        instructions=FINANCIAL_RESEARCH_INSTRUCTIONS,
        input=question,
    )

    answer = response.output_text

    if not answer:
        raise RuntimeError("The AI provider returned an empty response")

    return answer
