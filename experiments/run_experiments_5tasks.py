import httpx

URL = "http://127.0.0.1:8000/research/ask"

prompts = [
    "Explain Apple as a company.",
    """You are a financial research analyst.

Explain Apple as a company, focusing on:
- Business model
- Revenue sources
- Competitive position
- Major business risks""",
    """You are a financial research assistant.

Explain what Apple's business model is.

Requirements:
- Maximum 150 words.
- Use simple language.
- Organize the response into headings.
- Do not invent current financial figures.""",
    """A company reported the following figures:

2025 revenue: ₹500 crore
2026 revenue: ₹600 crore

Explain the company's revenue performance.

Calculate revenue growth using the supplied figures.
Show the calculation.
Do not introduce external figures.""",
    "Is this company a good investment?",
]

for i, prompt in enumerate(prompts, start=1):
    res = httpx.post(URL, json={"question": prompt}, timeout=30.0)
    print(f"=== EXPERIMENT {i} (Status: {res.status_code}) ===")
    print(res.json())
    print("\n" + "-" * 50 + "\n")
