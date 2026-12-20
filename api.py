
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import httpx

from fake_news_detector.prediction import predict_news
from fake_news_detector.article_scraper import scrape_article


app = FastAPI(
    title="Fake News Detection API",
    description="API for predicting whether news articles are fake or real.",
    version="1.0.0"
)


class NewsRequest(BaseModel):
    article_text: str = Field(
        ...,
        min_length=1,
        description="The complete news article text."
    )


class URLRequest(BaseModel):
    url: str = Field(
        ...,
        min_length=8,
        description="The URL of an individual news article."
    )


@app.get("/")
def home():
    return {
        "message": "Fake News Detection API is running.",
        "documentation": "/docs"
    }


@app.post("/predict")
def predict_article(request: NewsRequest):
    """Predict whether submitted news text is fake or real."""

    try:
        result = predict_news(request.article_text)

        return {
            "prediction": result["prediction"],
            "confidence": result["confidence"],
            "confidence_level": result["confidence_level"],
            "warning": result["warning"]
        }

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except FileNotFoundError as error:
        raise HTTPException(status_code=500, detail=str(error))


@app.post("/predict-url")
async def predict_article_url(request: URLRequest):
    """Scrape an individual news article and predict its classification."""

    try:
        article = await scrape_article(request.url)

        result = predict_news(
            article["title"] + "\n" + article["content"]
        )

        return {
            "title": article["title"],
            "url": article["url"],
            "word_count": len(article["content"].split()),
            "prediction": result["prediction"],
            "confidence": result["confidence"],
            "confidence_level": result["confidence_level"],
            "warning": result["warning"]
        }

    except httpx.HTTPError as error:
        raise HTTPException(
            status_code=400,
            detail="Unable to download the article: " + str(error)
        )

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except FileNotFoundError as error:
        raise HTTPException(status_code=500, detail=str(error))
