
import asyncio
import re

from fake_news_detector.ai_fact_checker import analyze_claim
from fake_news_detector.google_fact_check import search_fact_checks
from fake_news_detector.news_search import search_news
from fake_news_detector.prediction import predict_news


async def collect_evidence(query):
    """
    Collect evidence from Google Fact Check and Google News
    concurrently.
    """

    fact_check_task = search_fact_checks(
        query,
        page_size=5
    )

    news_task = search_news(
        query,
        max_records=8,
        timespan="7d"
    )

    fact_check_result, news_result = await asyncio.gather(
        fact_check_task,
        news_task,
        return_exceptions=True
    )

    fact_checks = []
    news_articles = []
    errors = []

    if isinstance(fact_check_result, Exception):
        errors.append(
            f"Google Fact Check: {fact_check_result}"
        )
    else:
        fact_checks = fact_check_result

    if isinstance(news_result, Exception):
        errors.append(
            f"Google News: {news_result}"
        )
    else:
        news_articles = news_result

    return {
        "fact_checks": fact_checks,
        "news_articles": news_articles,
        "errors": errors
    }


def prepare_gemini_evidence(fact_checks, news_articles):
    """
    Prepare Google Fact Check and Google News results
    in a format that Gemini can understand.
    """

    evidence = []

    for item in fact_checks[:4]:
        evidence.append({
            "title": item.get("review_title", ""),
            "source": item.get("publisher", "Unknown"),
            "date": item.get("review_date", "Unknown"),
            "url": item.get("url", ""),
            "snippet": (
                f"Previously fact-checked claim: "
                f"{item.get('claim', '')}. "
                f"Published rating: {item.get('rating', '')}"
            )
        })

    for item in news_articles[:4]:
        evidence.append({
            "title": item.get("title", ""),
            "source": item.get("source", "Unknown"),
            "date": item.get("date", "Unknown"),
            "url": item.get("url", ""),
            "snippet": item.get("snippet", "")
        })

    return evidence


def extract_gemini_verdict(gemini_result):
    """
    Extract Gemini's verdict from its response.
    """

    if isinstance(gemini_result, dict):

        verdict_text = str(
            gemini_result.get("verdict", "")
        )

        if not verdict_text:
            verdict_text = str(
                gemini_result.get("text", "")
            )

        if not verdict_text:
            verdict_text = str(
                gemini_result.get("response", "")
            )

    else:
        verdict_text = str(gemini_result or "")

    supported_verdicts = [
        "SUPPORTED BY EVIDENCE",
        "CONTRADICTED BY EVIDENCE",
        "MIXED EVIDENCE",
        "INSUFFICIENT EVIDENCE"
    ]

    for verdict in supported_verdicts:

        if re.search(
            r"\b" + re.escape(verdict) + r"\b",
            verdict_text,
            re.IGNORECASE
        ):
            return verdict

    return "INSUFFICIENT EVIDENCE"


def get_final_verdict(gemini_result):
    """
    Gemini is the only system responsible for
    determining the application's final verdict.
    """

    gemini_verdict = extract_gemini_verdict(
        gemini_result
    )

    verdict_mapping = {
        "SUPPORTED BY EVIDENCE": "REAL NEWS",
        "CONTRADICTED BY EVIDENCE": "FAKE NEWS",
        "MIXED EVIDENCE": "MISLEADING / MIXED EVIDENCE",
        "INSUFFICIENT EVIDENCE": "UNVERIFIED"
    }

    return {
        "gemini_verdict": gemini_verdict,
        "final_verdict": verdict_mapping[gemini_verdict]
    }


def run_full_analysis(article_text, article_title=""):
    """
    Complete news analysis workflow.

    1. Run the Machine Learning prediction.
    2. Search Google Fact Check.
    3. Search Google News.
    4. Send collected evidence to Gemini.
    5. Use Gemini's assessment as the final verdict.

    Machine Learning does not control the final verdict.
    """

    if not isinstance(article_text, str) or not article_text.strip():
        raise ValueError(
            "Please provide valid article text."
        )

    # STEP 1: Machine Learning analysis.
    ml_result = predict_news(article_text)

    # STEP 2: Prepare the search query.
    if article_title and article_title.strip():
        search_query = article_title.strip()
    else:
        search_query = " ".join(
            article_text.split()[:25]
        )

    search_query = search_query[:250]

    # STEP 3: Collect Google evidence.
    search_results = asyncio.run(
        collect_evidence(search_query)
    )

    fact_checks = search_results["fact_checks"]
    news_articles = search_results["news_articles"]
    errors = search_results["errors"]

    # STEP 4: Prepare evidence for Gemini.
    evidence = prepare_gemini_evidence(
        fact_checks,
        news_articles
    )

    gemini_result = None
    gemini_error = None

    # STEP 5: Ask Gemini to assess the article.
    try:

        gemini_result = analyze_claim(
            article_text,
            evidence=evidence
        )

    except Exception as error:

        gemini_error = str(error)

    # STEP 6: Determine the final verdict using Gemini only.
    if gemini_error:

        gemini_verdict = "ANALYSIS FAILED"
        final_verdict = "ANALYSIS UNAVAILABLE"

    else:

        verdict_result = get_final_verdict(
            gemini_result
        )

        gemini_verdict = verdict_result["gemini_verdict"]
        final_verdict = verdict_result["final_verdict"]

    # STEP 7: Return all analysis results.
    return {
        "ml_result": ml_result,
        "fact_checks": fact_checks,
        "news_articles": news_articles,
        "gemini_result": gemini_result,
        "gemini_error": gemini_error,
        "gemini_verdict": gemini_verdict,
        "final_verdict": final_verdict,
        "search_errors": errors,
        "search_query": search_query,
        "evidence_count": len(evidence)
    }
