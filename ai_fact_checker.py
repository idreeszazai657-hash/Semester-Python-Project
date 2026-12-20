
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from google import genai


# Locate the environment file.
if getattr(sys, "frozen", False):
    ENV_FILE = Path(sys.executable).resolve().parent / ".env"
else:
    PROJECT_ROOT = Path(__file__).resolve().parents[2]
    ENV_FILE = PROJECT_ROOT / ".env"

load_dotenv(ENV_FILE)

GEMINI_MODEL = "gemini-3.5-flash-lite"


def analyze_claim(claim, evidence=None):
    """Analyze a news claim using Gemini and supplied evidence."""

    if not isinstance(claim, str) or not claim.strip():
        raise ValueError("Please provide a news claim to analyze.")

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError(
            "Gemini API key was not found. Check your .env file."
        )

    if evidence is None:
        evidence = []

    if not isinstance(evidence, list):
        raise ValueError("Evidence must be provided as a list.")

    evidence_text = ""

    for index, item in enumerate(evidence[:8], start=1):
        if not isinstance(item, dict):
            continue

        evidence_text += (
            f"\nEvidence {index}:\n"
            f"Title: {str(item.get('title', 'Not provided'))[:500]}\n"
            f"Source: {str(item.get('source', 'Unknown source'))[:200]}\n"
            f"Date: {str(item.get('date', 'Not provided'))[:100]}\n"
            f"URL: {str(item.get('url', 'Not provided'))[:1000]}\n"
            f"Information: {str(item.get('snippet', 'Not provided'))[:2000]}\n"
        )

    if not evidence_text:
        evidence_text = "No external evidence was provided."

    prompt = f"""
You are an evidence-based news fact-checking assistant.

Assess the news claim using ONLY the supplied evidence.

NEWS CLAIM OR ARTICLE:
{claim[:12000]}

EXTERNAL EVIDENCE:
{evidence_text}

RULES:
1. Compare the claim carefully with the supplied evidence.
2. Never invent facts, sources, quotations, or URLs.
3. Do not assume a claim is true simply because it appears in an article.
4. Give greater consideration to reliable and relevant sources.
5. Google News headlines are supporting information, not proof.
6. If evidence is insufficient, say so. Do not guess.
7. Explain conflicting evidence and limitations.
8. Do not use a machine-learning prediction to determine your verdict.

Choose exactly ONE verdict:

SUPPORTED BY EVIDENCE
CONTRADICTED BY EVIDENCE
MIXED EVIDENCE
INSUFFICIENT EVIDENCE

Use this response structure:

VERDICT: [ONE OF THE FOUR VERDICTS]

SUMMARY:
Explain your assessment clearly.

SUPPORTING EVIDENCE:
Explain which supplied sources support or contradict the claim.

LIMITATIONS:
Explain missing information or conflicting evidence.

FINAL ASSESSMENT:
Give a short conclusion based only on the available evidence.
"""

    try:
        client = genai.Client(api_key=api_key)

        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt
        )

        result = response.text

        if not result or not result.strip():
            raise RuntimeError("Gemini returned an empty response.")

        return result.strip()

    except Exception as error:
        raise RuntimeError(
            f"AI fact-checking failed: {error}"
        ) from error
