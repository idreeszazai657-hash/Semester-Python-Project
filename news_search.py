
import asyncio
import html
import re
import xml.etree.ElementTree as ET

import httpx


GOOGLE_NEWS_URL = "https://news.google.com/rss/search"


async def search_news(query, max_records=8, timespan="7d"):
    """
    Search Google News RSS for recent news articles.

    Returns article titles, links, publishers, dates and descriptions.
    No API key is required.
    """

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Please provide a valid search query.")

    if not isinstance(max_records, int) or not 1 <= max_records <= 20:
        raise ValueError("max_records must be between 1 and 20.")

    if timespan not in ("1d", "7d", "30d", "3m"):
        raise ValueError("Unsupported timespan.")

    search_query = f"{query.strip()[:250]} when:{timespan}"

    parameters = {
        "q": search_query,
        "hl": "en-PK",
        "gl": "PK",
        "ceid": "PK:en"
    }

    headers = {
        "User-Agent": "Mozilla/5.0 FakeNewsDetectionProject/1.0"
    }

    try:
        async with httpx.AsyncClient(
            timeout=30.0,
            follow_redirects=True,
            headers=headers
        ) as client:

            response = await client.get(
                GOOGLE_NEWS_URL,
                params=parameters
            )

            response.raise_for_status()

        try:
            root = ET.fromstring(response.content)
        except ET.ParseError as error:
            raise RuntimeError(
                "Google News returned invalid RSS data."
            ) from error

        results = []

        for item in root.findall("./channel/item"):

            if len(results) >= max_records:
                break

            title = item.findtext("title", default="No title")
            link = item.findtext("link", default="")
            date = item.findtext("pubDate", default="Unknown")
            description = item.findtext(
                "description",
                default=""
            )

            source_element = item.find("source")

            if source_element is not None:
                source = source_element.text or "Unknown"
                source_url = source_element.get("url", "")
            else:
                source = "Unknown"
                source_url = ""

            # Remove HTML tags from the description.
            description = re.sub(
                r"<[^>]+>",
                " ",
                description
            )

            description = html.unescape(description).strip()

            results.append({
                "title": html.unescape(title),
                "url": link,
                "source": source,
                "source_url": source_url,
                "date": date,
                "snippet": description[:1500]
            })

        return results

    except httpx.HTTPStatusError as error:
        if error.response.status_code == 429:
            raise RuntimeError(
                "Google News rate limit reached. "
                "Please wait before trying again."
            ) from error

        raise RuntimeError(
            f"Google News returned HTTP "
            f"{error.response.status_code}."
        ) from error

    except httpx.HTTPError as error:
        raise RuntimeError(
            f"Could not connect to Google News: {error}"
        ) from error


