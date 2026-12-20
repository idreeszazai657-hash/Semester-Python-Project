
import asyncio
import json
from urllib.parse import urlparse

import httpx
from bs4 import BeautifulSoup
from playwright.async_api import async_playwright

from fake_news_detector.prediction import predict_news


MINIMUM_ARTICLE_WORDS = 50
HTTP_TIMEOUT = 30
BROWSER_TIMEOUT = 45000
MAX_HTTP_ATTEMPTS = 2


def count_words(text):
    """Return the number of words in a text."""
    return len(text.split())


def is_article_page(soup, url):
    """Check whether a page appears to be an individual article."""

    parsed_url = urlparse(url)
    path_parts = [
        part.lower()
        for part in parsed_url.path.strip("/").split("/")
        if part
    ]

    # Check article metadata.
    og_type = soup.find("meta", property="og:type")

    if og_type:
        value = og_type.get("content", "").lower()
        if value in ("article", "newsarticle"):
            return True

    # Check structured data.
    for script in soup.find_all(
        "script",
        type="application/ld+json"
    ):
        try:
            data = json.loads(script.string or script.get_text())

            if contains_article_type(data):
                return True

        except (json.JSONDecodeError, TypeError):
            continue

    # Common URL patterns.
    article_words = ("article", "articles", "story", "stories")

    if any(
        word in part
        for part in path_parts
        for word in article_words
    ):
        return True

    # Numeric article ID followed by a descriptive slug.
    if (
        len(path_parts) >= 2
        and any(part.isdigit() for part in path_parts)
        and len(path_parts[-1]) > 10
    ):
        return True

    # A page with an actual headline and sufficient content
    # may be an article even without structured metadata.
    if soup.find("h1"):
        text = extract_article_content(soup)

        if count_words(text) >= MINIMUM_ARTICLE_WORDS:
            return True

    return False


def contains_article_type(data):
    """Find article types inside JSON-LD structured data."""

    accepted_types = {
        "Article",
        "NewsArticle",
        "ReportageNewsArticle",
        "BlogPosting"
    }

    if isinstance(data, list):
        return any(contains_article_type(item) for item in data)

    if isinstance(data, dict):
        article_type = data.get("@type", [])

        if isinstance(article_type, str):
            article_type = [article_type]

        if any(item in accepted_types for item in article_type):
            return True

        return any(
            contains_article_type(value)
            for value in data.values()
            if isinstance(value, (dict, list))
        )

    return False


def extract_title(soup):
    """Extract the article headline."""

    heading = soup.find("h1")

    if heading:
        title = heading.get_text(" ", strip=True)
        if title:
            return title

    for property_name in ("og:title", "twitter:title"):
        metadata = soup.find("meta", property=property_name)

        if metadata and metadata.get("content"):
            return metadata["content"].strip()

    if soup.title:
        return soup.title.get_text(strip=True)

    return "Untitled article"


def extract_structured_article(soup):
    """Extract article text from JSON-LD structured data."""

    def inspect_item(item):
        if isinstance(item, list):
            for child in item:
                result = inspect_item(child)
                if result:
                    return result

        elif isinstance(item, dict):
            article_body = item.get("articleBody")

            if (
                isinstance(article_body, str)
                and count_words(article_body) >= MINIMUM_ARTICLE_WORDS
            ):
                return article_body.strip()

            for value in item.values():
                if isinstance(value, (dict, list)):
                    result = inspect_item(value)
                    if result:
                        return result

        return None

    for script in soup.find_all(
        "script",
        type="application/ld+json"
    ):
        try:
            data = json.loads(script.string or script.get_text())
            result = inspect_item(data)

            if result:
                return result

        except (json.JSONDecodeError, TypeError):
            continue

    return None


def extract_paragraphs(container):
    """Extract readable paragraphs from an HTML container."""

    if container is None:
        return []

    paragraphs = []

    for paragraph in container.find_all("p"):
        text = paragraph.get_text(" ", strip=True)

        if len(text) > 40 and text not in paragraphs:
            paragraphs.append(text)

    return paragraphs


def extract_article_content(soup):
    """Extract article text using multiple common HTML layouts."""

    structured_text = extract_structured_article(soup)

    if structured_text:
        return structured_text

    # Work on a copy so other extraction methods can use the original.
    soup = BeautifulSoup(str(soup), "html.parser")

    for element in soup([
        "script",
        "style",
        "nav",
        "footer",
        "header",
        "aside",
        "form",
        "noscript",
        "svg"
    ]):
        element.decompose()

    selectors = [
        "article",
        "main",
        '[itemprop="articleBody"]',
        '[role="main"]',
        ".article-content",
        ".article__content",
        ".article-body",
        ".article__body",
        ".post-content",
        ".entry-content",
        ".content-body",
        ".story-content",
        ".story-body",
        ".news-content",
        ".news-article",
        ".single-content",
        "#article-content",
        "#article-body"
    ]

    best_paragraphs = []

    for selector in selectors:
        for container in soup.select(selector):
            paragraphs = extract_paragraphs(container)

            if count_words(" ".join(paragraphs)) > count_words(
                " ".join(best_paragraphs)
            ):
                best_paragraphs = paragraphs

    # Fallback: inspect all paragraphs on the page.
    if count_words(" ".join(best_paragraphs)) < MINIMUM_ARTICLE_WORDS:
        page_paragraphs = extract_paragraphs(soup.body or soup)

        if count_words(" ".join(page_paragraphs)) > count_words(
            " ".join(best_paragraphs)
        ):
            best_paragraphs = page_paragraphs

    return "\n\n".join(best_paragraphs)


def extract_visible_browser_text(soup):
    """Extract readable text from rendered article containers."""

    selectors = [
        "article",
        "main",
        '[itemprop="articleBody"]',
        '[role="main"]',
        ".article-content",
        ".article-body",
        ".post-content",
        ".story-content",
        ".news-content"
    ]

    best_text = ""

    for selector in selectors:
        for element in soup.select(selector):
            text = element.get_text("\n", strip=True)

            if count_words(text) > count_words(best_text):
                best_text = text

    return best_text


async def scrape_with_http(url):
    """Attempt to retrieve and extract an article using HTTPX."""

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0 Safari/537.36"
        ),
        "Accept": (
            "text/html,application/xhtml+xml,"
            "application/xml;q=0.9,*/*;q=0.8"
        ),
        "Accept-Language": "en-US,en;q=0.9"
    }

    last_error = None

    for attempt in range(MAX_HTTP_ATTEMPTS):
        try:
            async with httpx.AsyncClient(
                headers=headers,
                timeout=HTTP_TIMEOUT,
                follow_redirects=True
            ) as client:

                response = await client.get(url)
                response.raise_for_status()

            soup = BeautifulSoup(response.text, "html.parser")

            if not is_article_page(soup, url):
                raise ValueError(
                    "This appears to be a homepage or category page. "
                    "Please enter an individual news article URL."
                )

            title = extract_title(soup)
            content = extract_article_content(soup)

            if count_words(content) >= MINIMUM_ARTICLE_WORDS:
                return {
                    "title": title,
                    "content": content,
                    "url": url
                }

            raise ValueError(
                "The HTTP request succeeded, but insufficient article "
                "text was extracted."
            )

        except ValueError:
            raise

        except httpx.HTTPStatusError as error:
            last_error = error

            # Retrying an identical HTTP status is unlikely to help.
            break

        except (httpx.TimeoutException, httpx.NetworkError) as error:
            last_error = error

            if attempt < MAX_HTTP_ATTEMPTS - 1:
                await asyncio.sleep(1)

    raise RuntimeError(
        "HTTP extraction failed: " + str(last_error)
    ) from last_error


async def scrape_with_browser(url):
    """Retrieve and extract an article using a real Chromium browser."""

    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(headless=True)

        try:
            page = await browser.new_page(
                user_agent=(
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 Chrome/120.0 Safari/537.36"
                ),
                viewport={
                    "width": 1366,
                    "height": 768
                }
            )

            await page.goto(
                url,
                wait_until="domcontentloaded",
                timeout=BROWSER_TIMEOUT
            )

            try:
                await page.wait_for_load_state(
                    "networkidle",
                    timeout=10000
                )
            except Exception:
                pass

            await page.wait_for_timeout(2000)

            rendered_html = await page.content()
            soup = BeautifulSoup(rendered_html, "html.parser")

            if not is_article_page(soup, url):
                raise ValueError(
                    "This appears to be a homepage or category page. "
                    "Please enter an individual news article URL."
                )

            title = extract_title(soup)
            content = extract_article_content(soup)

            if count_words(content) < MINIMUM_ARTICLE_WORDS:
                content = extract_visible_browser_text(soup)

            if count_words(content) < MINIMUM_ARTICLE_WORDS:
                content = await page.locator("body").inner_text()

            if count_words(content) < MINIMUM_ARTICLE_WORDS:
                raise ValueError(
                    "The browser opened the page, but could not extract "
                    "enough article text. The publisher may restrict "
                    "automated access or require a subscription."
                )

            return {
                "title": title,
                "content": content,
                "url": url
            }

        finally:
            await browser.close()


async def scrape_article(url):
    """Extract an article using HTTPX with browser fallback."""

    if not isinstance(url, str) or not url.strip():
        raise ValueError("Please enter an article URL.")

    url = url.strip()
    parsed_url = urlparse(url)

    if (
        parsed_url.scheme not in ("http", "https")
        or not parsed_url.netloc
        or not parsed_url.hostname
    ):
        raise ValueError(
            "Please enter a valid HTTP or HTTPS article URL."
        )

    http_error = None

    # First attempt: lightweight HTTP extraction.
    try:
        return await scrape_with_http(url)

    except ValueError as error:
        # Do not try a browser for a clearly identified homepage.
        if "homepage or category page" in str(error):
            raise

        http_error = error

    except Exception as error:
        http_error = error

    # Second attempt: browser extraction.
    try:
        return await scrape_with_browser(url)

    except Exception as browser_error:
        if isinstance(browser_error, ValueError):
            raise

        raise ValueError(
            "Both extraction methods failed.\n"
            "HTTP method: " + str(http_error) + "\n"
            "Browser method: " + str(browser_error) + "\n"
            "Check your internet connection or whether the publisher "
            "allows automated access."
        ) from browser_error


async def main():
    print("=" * 55)
    print("       NEWS ARTICLE SCRAPER AND DETECTOR")
    print("=" * 55)

    url = input("\nEnter a news article URL: ").strip()

    try:
        article = await scrape_article(url)

        print("\nARTICLE SUCCESSFULLY EXTRACTED")
        print("-" * 55)

        print("Title:", article["title"])

        print("\nArticle preview:")
        print(article["content"][:700])

        print("\nTotal words:", count_words(article["content"]))

        result = predict_news(
            article["title"] + "\n" + article["content"]
        )

        print("\n========== ML PREDICTION ==========")
        print("Result:", result["prediction"])
        print("Confidence:", str(result["confidence"]) + "%")
        print("Confidence level:", result["confidence_level"])
        print("Notice:", result["warning"])
        print("==================================")

    except (httpx.HTTPError, ValueError, OSError, RuntimeError) as error:
        print("\nUnable to process article:", error)


if __name__ == "__main__":
    asyncio.run(main())
