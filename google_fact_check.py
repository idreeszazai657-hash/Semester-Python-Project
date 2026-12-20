
import os
import sys
from pathlib import Path

import httpx
from dotenv import load_dotenv


# Locate the .env file.
if getattr(sys, "frozen", False):
    ENV_FILE = Path(sys.executable).resolve().parent / ".env"
else:
    PROJECT_ROOT = Path(__file__).resolve().parents[2]
    ENV_FILE = PROJECT_ROOT / ".env"

load_dotenv(ENV_FILE)

API_URL = "https://factchecktools.googleapis.com/v1alpha1/claims:search"


async def search_fact_checks(query, page_size=5, language="en"):
    """Search Google's database of previously fact-checked claims."""

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Please provide a valid search query.")

    if not isinstance(page_size, int) or not 1 <= page_size <= 10:
        raise ValueError("page_size must be between 1 and 10.")

    api_key = os.getenv("GOOGLE_FACT_CHECK_API_KEY")

    if not api_key:
        raise RuntimeError(
            "Google Fact Check API key was not found. "
            "Check your project .env file."
        )

    parameters = {
        "key": api_key,
        "query": query.strip()[:500],
        "languageCode": language,
        "pageSize": page_size
    }

    try:
        async with httpx.AsyncClient(
            timeout=httpx.Timeout(30.0),
            follow_redirects=True
        ) as client:

            response = await client.get(
                API_URL,
                params=parameters
            )

            response.raise_for_status()
            data = response.json()

        claims = data.get("claims", [])
        results = []

        for claim in claims:
            reviews = claim.get("claimReview", [])

            for review in reviews:
                publisher = review.get("publisher", {})

                results.append({
                    "claim": claim.get("text", ""),
                    "claimant": claim.get("claimant", "Unknown"),
                    "claim_date": claim.get("claimDate", "Unknown"),
                    "review_title": review.get("title", ""),
                    "rating": review.get(
                        "textualRating",
                        "No rating provided"
                    ),
                    "publisher": publisher.get(
                        "name",
                        "Unknown publisher"
                    ),
                    "publisher_site": publisher.get("site", ""),
                    "review_date": review.get("reviewDate", "Unknown"),
                    "url": review.get("url", ""),
                    "language": review.get("languageCode", "")
                })

        return results

    except httpx.HTTPStatusError as error:
        status = error.response.status_code
        response_text = error.response.text[:500]

        if status == 400:
            message = "Invalid Google Fact Check API request."

        elif status == 403:
            message = (
                "Google denied API access. Check API activation, "
                "key restrictions and billing/project settings."
            )

        elif status == 429:
            message = "Google Fact Check API quota or rate limit reached."

        else:
            message = (
                f"Google Fact Check API returned HTTP {status}: "
                f"{response_text}"
            )

        raise RuntimeError(message) from error

    except httpx.TimeoutException as error:
        raise RuntimeError(
            "Google Fact Check API request timed out."
        ) from error

    except httpx.ConnectError as error:
        raise RuntimeError(
            f"Could not establish a connection to Google: "
            f"{type(error).__name__}: {error!r}"
        ) from error

    except httpx.HTTPError as error:
        raise RuntimeError(
            f"Google Fact Check network error: "
            f"{type(error).__name__}: {error!r}"
        ) from error

    except ValueError as error:
        raise RuntimeError(
            "Google Fact Check API returned invalid JSON."
        ) from error
