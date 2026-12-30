# app/services/analysis_service.py
import os
from app.schemas.analysis import CompanyAnalysis
from app.services.llm_service import get_llm_client
from app.prompts.research_prompts import COMPANY_ANALYSIS_PROMPT


def _build_strict_schema(model_cls: type[CompanyAnalysis]) -> dict:
    raw = model_cls.model_json_schema()
    defs = raw.pop("$defs", {})

    def _clean(node: dict) -> dict:
        if "$ref" in node:
            ref_name = node["$ref"].split("/")[-1]
            node = dict(defs[ref_name])
        if node.get("type") == "object" and "properties" in node:
            node["additionalProperties"] = False
            node["required"] = list(node["properties"].keys())
            node["properties"] = {
                k: _clean(v) for k, v in node["properties"].items()
            }
        elif "items" in node and isinstance(node["items"], dict):
            node["items"] = _clean(node["items"])
        return node

    return _clean(raw)



async def analyze_company(company: str, context: str) -> CompanyAnalysis:
    client = get_llm_client()
    model_name = os.environ.get("OPENAI_MODEL", "openai/gpt-oss-20b")

    response = await client.responses.create(
        model=model_name,
        instructions=COMPANY_ANALYSIS_PROMPT,
        input=f"""
        Analyze the following company using only the information supplied.

        Company: {company}

        Financial information:
        {context}

        If information is unavailable, use null for unavailable metrics and list missing information.
        Do not invent financial figures.
        """,
        text={
            "format": {
                "type": "json_schema",
                "name": "company_analysis",
                "strict": True,
                "schema": _build_strict_schema(CompanyAnalysis),
            }
        },
    )

    if getattr(response, "status", None) == "incomplete":
        raise ValueError("Model response was incomplete (token limit or interruption).")

    for item in getattr(response, "output", []) or []:
        if getattr(item, "type", None) == "message":
            for content in getattr(item, "content", []) or []:
                if getattr(content, "type", None) == "refusal":
                    raise ValueError(f"Model refused request: {content.refusal}")
    
    if not response.output_text:
        raise ValueError("The model did not return any output text.")

    return CompanyAnalysis.model_validate_json(response.output_text)
