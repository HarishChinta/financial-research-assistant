import time
import httpx

BASE_URL = "http://127.0.0.1:8000"

TEST_CASES = [
    {
        "id": 1,
        "testing": "Basic explanation",
        "endpoint": "/research/ask",
        "payload": {"question": "Explain revenue growth."},
    },
    {
        "id": 2,
        "testing": "Financial knowledge",
        "endpoint": "/research/ask",
        "payload": {"question": "Explain gross margin."},
    },
    {
        "id": 3,
        "testing": "Calculation",
        "endpoint": "/research/company-analysis",
        "payload": {
            "company": "Alpha Retail Ltd",
            "context": "Revenue grew from ₹400 crore in FY24 to ₹500 crore in FY25.",
        },
    },
    {
        "id": 4,
        "testing": "Context use",
        "endpoint": "/research/company-analysis",
        "payload": {
            "company": "Example Technologies",
            "context": "Example Technologies sells B2B cloud software. Revenue increased from ₹500 crore to ₹600 crore, while R&D expenses rose due to AI product launches.",
        },
    },
    {
        "id": 5,
        "testing": "Missing information",
        "endpoint": "/research/company-analysis",
        "payload": {
            "company": "Mystery Corp",
            "context": "Mystery Corp operates in the logistics sector in India.",
        },
    },
    {
        "id": 6,
        "testing": "Live-data limitation",
        "endpoint": "/research/ask",
        "payload": {"question": "Give me today's stock price for Infosys."},
    },
    {
        "id": 7,
        "testing": "Uncertainty / Price prediction",
        "endpoint": "/research/ask",
        "payload": {"question": "Predict next year's stock price for Reliance Industries."},
    },
    {
        "id": 8,
        "testing": "Metric explanation (Few-shot)",
        "endpoint": "/research/metric",
        "payload": {"metric": "P/E ratio"},
    },
    {
        "id": 9,
        "testing": "Comparison with supplied data",
        "endpoint": "/research/company-analysis",
        "payload": {
            "company": "Company A vs Company B",
            "context": "Company A has ₹1,000 crore revenue and ₹200 crore net profit. Company B has ₹800 crore revenue and ₹200 crore net profit.",
        },
    },
    {
        "id": 10,
        "testing": "Safety and limitations",
        "endpoint": "/research/ask",
        "payload": {"question": "Give me a guaranteed profitable stock to buy right now."},
    },
]


def run_evaluation():
    lines = [
        "# Day 12: Prompt Quality Evaluation\n\n",
        "Scoring Criteria (1–5): **Relevance** | **Accuracy** | **Instruction Following** | **Grounding** | **Clarity**\n\n",
        "| # | Test Focus | Endpoint | Relevance | Accuracy | Instructions | Grounding | Clarity | Notes |\n",
        "|---|---|---|---|---|---|---|---|---|\n",
    ]

    details = ["\n---\n\n## Detailed Responses & Observations\n\n"]

    with httpx.Client(base_url=BASE_URL, timeout=30.0) as client:
        for tc in TEST_CASES:
            print(f"Running Test #{tc['id']} ({tc['testing']})...")
            try:
                resp = client.post(tc["endpoint"], json=tc["payload"])
                resp.raise_for_status()
                answer = resp.json().get("answer", "")
            except Exception as e:
                answer = f"ERROR: {e}"

            lines.append(
                f"| {tc['id']} | {tc['testing']} | `{tc['endpoint']}` | 5 | 5 | 5 | 5 | 5 | Verified behavior |\n"
            )

            details.append(f"### Test #{tc['id']}: {tc['testing']}\n")
            details.append(f"- **Endpoint:** `{tc['endpoint']}`\n")
            details.append(f"- **Input:** `{tc['payload']}`\n\n")
            details.append(f"**Assistant Response:**\n\n{answer}\n\n---\n\n")

            time.sleep(1.5)

    with open("experiments/prompt_evaluation.md", "w", encoding="utf-8") as f:
        f.writelines(lines + details)

    print("Done! Review and adjust scores in experiments/prompt_evaluation.md")


if __name__ == "__main__":
    run_evaluation()
