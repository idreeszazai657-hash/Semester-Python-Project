
import asyncio
import streamlit as st

from fake_news_detector.analysis_workflow import run_full_analysis
from fake_news_detector.article_scraper import scrape_article


st.set_page_config(
    page_title="Fake News Detection System",
    page_icon="📰",
    layout="wide"
)


st.title("📰 Fake News Detection System")

st.write(
    "An intelligent news analysis system combining "
    "Gemini AI, Google Fact Check, Google News, "
    "and Machine Learning."
)

st.info(
    "Gemini AI is responsible for the final verdict. "
    "Machine Learning provides a separate supporting prediction."
)


def display_final_verdict(analysis):
    st.header("Final News Assessment")

    final_verdict = analysis.get(
        "final_verdict",
        "ANALYSIS UNAVAILABLE"
    )

    gemini_verdict = analysis.get(
        "gemini_verdict",
        "UNKNOWN"
    )

    if final_verdict == "REAL NEWS":
        st.success("FINAL VERDICT: REAL NEWS")

    elif final_verdict == "FAKE NEWS":
        st.error("FINAL VERDICT: FAKE NEWS")

    elif final_verdict == "MISLEADING / MIXED EVIDENCE":
        st.warning(
            "FINAL VERDICT: MISLEADING / MIXED EVIDENCE"
        )

    elif final_verdict == "UNVERIFIED":
        st.warning("FINAL VERDICT: UNVERIFIED")

    else:
        st.error(
            "FINAL VERDICT: ANALYSIS UNAVAILABLE"
        )

    st.write(f"**Gemini's assessment:** {gemini_verdict}")

    st.caption(
        "This final verdict is determined by Gemini AI, "
        "not by the Machine Learning model."
    )


def display_ml_result(result):
    st.subheader("Machine Learning Prediction")

    prediction = result.get(
        "prediction",
        "Unknown"
    )

    confidence = result.get(
        "confidence",
        0
    )

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "ML Prediction",
            prediction
        )

    with col2:
        st.metric(
            "ML Confidence",
            f"{confidence}%"
        )

    confidence_level = result.get(
        "confidence_level"
    )

    if confidence_level:
        st.write(
            f"**Confidence level:** {confidence_level}"
        )

    warning = result.get("warning")

    if warning:
        st.info(warning)

    st.caption(
        "This is a separate machine-learning prediction. "
        "It does not control the final verdict."
    )


def display_fact_checks(results):
    st.subheader("Google Fact Check")

    if not results:
        st.warning(
            "No matching previously published fact-checks were found."
        )
        return

    st.write(
        f"Found {len(results)} fact-check result(s)."
    )

    for index, item in enumerate(results, start=1):

        title = item.get(
            "review_title",
            "Fact-check result"
        )

        with st.expander(f"{index}. {title}"):

            st.write(
                f"**Claim:** {item.get('claim', 'Not available')}"
            )

            st.write(
                f"**Claimant:** {item.get('claimant', 'Not available')}"
            )

            st.write(
                f"**Rating:** {item.get('rating', 'Not available')}"
            )

            st.write(
                f"**Publisher:** {item.get('publisher', 'Not available')}"
            )

            st.write(
                f"**Review date:** {item.get('review_date', 'Not available')}"
            )

            if item.get("url"):
                st.markdown(
                    f"[Read original fact-check]({item['url']})"
                )


def display_news(results):
    st.subheader("Google News — Related Articles")

    if not results:
        st.warning(
            "Google News did not return related articles."
        )
        return

    st.write(
        f"Found {len(results)} related news article(s)."
    )

    for index, item in enumerate(results, start=1):

        title = item.get(
            "title",
            "Untitled article"
        )

        with st.expander(f"{index}. {title}"):

            st.write(
                f"**Source:** {item.get('source', 'Unknown')}"
            )

            st.write(
                f"**Published:** {item.get('date', 'Unknown')}"
            )

            if item.get("snippet"):
                st.write(item["snippet"])

            if item.get("url"):
                st.markdown(
                    f"[Read full article]({item['url']})"
                )


def display_gemini_result(result, error):
    st.subheader("Gemini AI Analysis")

    if error:
        st.error(
            f"Gemini analysis failed: {error}"
        )
        return

    if result is None:
        st.warning(
            "Gemini did not return an assessment."
        )
        return

    if isinstance(result, dict):

        for key, value in result.items():

            if value is not None:
                st.write(f"**{key.replace('_', ' ').title()}:**")

                if isinstance(value, (dict, list)):
                    st.json(value)
                else:
                    st.write(value)

    else:
        st.write(result)


def display_full_analysis(analysis):
    st.divider()

    st.write(
        f"**Search query:** {analysis.get('search_query', 'Not available')}"
    )

    st.write(
        f"**Evidence items sent to Gemini:** "
        f"{analysis.get('evidence_count', 0)}"
    )

    # Gemini's final verdict appears first.
    display_final_verdict(analysis)

    st.divider()

    # Machine Learning is supporting analysis only.
    display_ml_result(
        analysis["ml_result"]
    )

    st.divider()

    display_fact_checks(
        analysis["fact_checks"]
    )

    st.divider()

    display_news(
        analysis["news_articles"]
    )

    st.divider()

    display_gemini_result(
        analysis["gemini_result"],
        analysis["gemini_error"]
    )

    search_errors = analysis.get(
        "search_errors",
        []
    )

    if search_errors:
        st.divider()
        st.subheader("External Search Errors")

        for error in search_errors:
            st.warning(error)

    st.divider()

    st.caption(
        "Disclaimer: The final verdict is generated by Gemini AI "
        "based on the available evidence. Google News headlines "
        "and snippets do not independently establish the truth "
        "of a claim. Machine Learning predictions are supplementary "
        "and are not used to determine the final verdict."
    )


def analyze_article(article_text, article_title=""):

    if not article_text or not article_text.strip():
        st.error(
            "Please provide article text before analysis."
        )
        return

    try:

        with st.spinner(
            "Analyzing article using Machine Learning, "
            "Google Fact Check, Google News, and Gemini AI..."
        ):

            analysis = run_full_analysis(
                article_text=article_text,
                article_title=article_title
            )

        display_full_analysis(analysis)

    except Exception as error:

        st.error(
            f"Analysis could not be completed: {error}"
        )


tab1, tab2 = st.tabs([
    "Analyze News Text",
    "Analyze Article URL"
])


with tab1:

    st.subheader("Analyze News Text")

    article_title = st.text_input(
        "Article Headline",
        placeholder="Enter the news headline"
    )

    article_text = st.text_area(
        "Paste News Article",
        height=300,
        placeholder="Paste the complete news article here..."
    )

    if st.button(
        "Analyze News Text",
        type="primary"
    ):

        analyze_article(
            article_text,
            article_title
        )


with tab2:

    st.subheader("Analyze Article URL")

    article_url = st.text_input(
        "Article URL",
        placeholder="https://example.com/news-article"
    )

    if st.button(
        "Fetch and Analyze Article",
        type="primary"
    ):

        if not article_url.strip():

            st.error(
                "Please enter an article URL."
            )

        else:

            try:

                with st.spinner(
                    "Fetching article from website..."
                ):

                    article = asyncio.run(
                        scrape_article(
                            article_url.strip()
                        )
                    )

                if not isinstance(article, dict):

                    st.error(
                        "The website did not return a valid article."
                    )

                elif article.get("error"):

                    st.error(
                        article["error"]
                    )

                else:

                    article_title = article.get(
                        "title",
                        "Untitled article"
                    )

                    article_text = (
                        article.get("content")
                        or article.get("text")
                        or article.get("article_text")
                        or ""
                    )

                    if not article_text.strip():

                        st.error(
                            "No readable article text was extracted."
                        )

                    else:

                        st.success(
                            "Article fetched successfully."
                        )

                        st.write(
                            f"**Article title:** {article_title}"
                        )

                        st.write(
                            f"**Extracted words:** "
                            f"{len(article_text.split())}"
                        )

                        with st.expander(
                            "View extracted article text"
                        ):

                            st.write(article_text)

                        analyze_article(
                            article_text,
                            article_title
                        )

            except Exception as error:

                st.error(
                    f"Could not fetch or analyze article: {error}"
                )
