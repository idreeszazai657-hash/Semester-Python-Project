# Fake News Detection System

## 1. Project Overview

The Fake News Detection System is a Python-based news analysis application that combines machine learning, artificial intelligence, external fact-checking services, news retrieval, and web scraping.

Users can submit news text manually or provide an article URL. The system retrieves and analyzes the article using multiple components:

- A machine-learning model predicts whether the text resembles fake or real examples from its training dataset.
- Google Fact Check searches for previously published fact-checks related to the submitted news.
- Google News retrieves related news articles as additional context.
- Gemini AI analyzes the available evidence and produces the main assessment.

The application also provides a graphical interface through Streamlit and REST API functionality through FastAPI.

This project was developed for the Software Construction and Development course.

## 2. Problem Statement

The spread of misleading information online makes it difficult for readers to assess the credibility of news. Manually reviewing large amounts of information and comparing claims against reliable sources can be time-consuming.

This project demonstrates how machine learning, artificial intelligence, web scraping, external APIs, and a graphical interface can be combined to assist with news analysis.

The system provides an automated assessment using available evidence and machine-learning predictions. Its results are intended to support users rather than replace professional fact-checking.

## 3. Project Objectives

- Develop a machine-learning model for news classification.
- Prepare and preprocess a labeled news dataset.
- Extract article content from news URLs.
- Implement asynchronous HTTP requests for article scraping.
- Use browser automation to improve compatibility with JavaScript-based websites.
- Integrate Gemini AI for evidence-based news assessment.
- Integrate Google Fact Check to retrieve previously published fact-checks.
- Retrieve related news articles through Google News.
- Develop a graphical user interface using Streamlit.
- Develop a REST API using FastAPI.
- Evaluate the model and test application functionality.
- Package the application as a Windows executable.

## 4. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Pandas | Dataset processing |
| Scikit-learn | Machine learning |
| TF-IDF | Text feature extraction |
| Logistic Regression | Classification algorithm |
| BeautifulSoup | HTML content extraction |
| HTTPX | Asynchronous HTTP requests |
| Playwright | Browser automation and JavaScript-based article extraction |
| FastAPI | REST API development |
| Streamlit | Graphical user interface |
| Gemini AI | Evidence-based news assessment |
| Google Fact Check API | Retrieval of previously published fact-checks |
| Google News RSS | Retrieval of related news articles |
| Python Dotenv | Environment variable management |
| Poetry | Dependency and project management |
| Pytest | Automated testing |
| PyInstaller | Windows executable packaging |
| Git and GitHub | Version control |

## 5. Main Features

### News Text Analysis

Users can manually enter news article text and submit it for analysis.

The system uses the available analysis components to produce an assessment.

### Article URL Analysis

Users can submit a news article URL.

The scraper attempts to retrieve the webpage and extract its headline and article content. It uses HTTP requests and HTML parsing, with Playwright browser automation as a fallback when ordinary HTTP extraction is unsuccessful.

### Machine-Learning Prediction

The system uses a Scikit-learn pipeline containing a TF-IDF vectorizer and Logistic Regression classifier.

It predicts whether the submitted text resembles fake or real examples from the training dataset.

This prediction is displayed separately as supporting information and is not treated as independent factual verification.

### Gemini AI Fact-Checking

Gemini AI analyzes the submitted news and the supporting evidence retrieved from external sources.

The assessment uses the following verdict categories:

- SUPPORTED BY EVIDENCE
- CONTRADICTED BY EVIDENCE
- MIXED EVIDENCE
- INSUFFICIENT EVIDENCE

The application translates these assessments into user-facing results:

- REAL NEWS
- FAKE NEWS
- MISLEADING / MIXED EVIDENCE
- UNVERIFIED

Gemini is responsible for the main assessment displayed by the application.

### Google Fact Check Integration

The system uses the Google Fact Check API to search for previously published fact-checks related to the submitted news.

When matching results are available, the application displays information such as the original claim, fact-checking publisher, review title, rating, date, and source URL.

The absence of matching results does not necessarily mean that a claim is true or false.

### Google News Integration

The application retrieves related news articles using Google News RSS.

These articles provide additional context for Gemini's analysis. News search results are supporting information and are not automatically treated as verified evidence.

### Confidence Information

The machine-learning component displays its prediction confidence and a confidence-level description.

This confidence refers to the model's prediction, not the probability that the article is factually true.

### REST API

The FastAPI application provides endpoints for text-based and URL-based predictions.

### Windows Executable

The application is packaged using PyInstaller for Windows distribution.

The complete distribution folder contains the executable and its required supporting files.

## 6. Dataset

The project uses the ISOT Fake News Dataset.

Dataset source:

https://onlineacademiccommunity.uvic.ca/isot/2022/11/27/fake-news-detection-datasets/

The original dataset contains:

- 23,481 fake news articles.
- 21,417 real news articles.

The preprocessing stage removes records with missing or empty content, removes duplicate articles, combines headlines and article text, and assigns numerical labels.

The processed dataset contains 39,103 records:

- Fake News: 17,907
- Real News: 21,196

The dataset mainly contains historical political and world news from 2016–2017. It should not be considered representative of all current news.

The original CSV files are not included in the Git repository. Download and extract the dataset into `data/raw/` before running preprocessing or model training.

## 7. Machine-Learning Model

The project uses a Scikit-learn Pipeline containing:

1. TF-IDF Vectorizer
2. Logistic Regression Classifier

The model is trained using an 80/20 training and testing split.

The recorded test accuracy is approximately 99.14% on the processed dataset.

This result applies to the particular dataset split used in the project. It does not represent guaranteed accuracy on current real-world news.

Dataset limitations, historical coverage, and possible source or writing-style biases can affect predictions.

The machine-learning model and Gemini AI perform different roles. The model classifies text based on patterns learned during training, while Gemini evaluates the available supporting evidence.

## 8. Project Structure

```text
Semester-Python-Project/
│
├── data/
│   ├── raw/
│   └── processed/
│       └── news_dataset.csv
│
├── models/
│   └── fake_news_model.joblib
│
├── src/
│   └── fake_news_detector/
│       ├── __init__.py
│       ├── ai_fact_checker.py
│       ├── analysis_workflow.py
│       ├── api.py
│       ├── article_scraper.py
│       ├── data_preprocessing.py
│       ├── google_fact_check.py
│       ├── model_training.py
│       ├── news_search.py
│       ├── prediction.py
│       └── streamlit_app.py
│
├── tests/
│   ├── test_api.py
│   └── test_prediction.py
│
├── docs/
│
├── run_app.py
├── pyproject.toml
├── poetry.lock
├── FakeNewsDetection.spec
├── README.md
├── .env.example
└── .gitignore
```

The packaged Windows application is located in:

```text
dist/
└── FakeNewsDetection/
    ├── FakeNewsDetection.exe
    ├── .env
    ├── ms-playwright/
    └── supporting application files
```

## 9. Installation and Setup

### Requirements

- Windows
- Python 3.13
- Poetry
- Internet connection
- Gemini API key
- Google Fact Check API key

### Clone the Repository

```powershell
git clone https://github.com/idreeszazai657-hash/Semester-Python-Project.git

cd Semester-Python-Project
```

### Install Dependencies

```powershell
poetry install
```

### Install the Playwright Chromium Browser

```powershell
poetry run playwright install chromium
```

### Configure API Keys

Create a `.env` file in the project's root directory.

Add the following environment variables:

```text
GEMINI_API_KEY=your_gemini_api_key_here
GOOGLE_FACT_CHECK_API_KEY=your_google_fact_check_api_key_here
```

Replace the placeholder values with valid API keys.

The application uses these keys to access Gemini AI and Google Fact Check.

A `.env.example` file is provided as a template. Do not publish real API keys in a public repository.

## 10. Running the Application

### Preprocess the Dataset

```powershell
poetry run python -m fake_news_detector.data_preprocessing
```

### Train the Machine-Learning Model

```powershell
poetry run python -m fake_news_detector.model_training
```

### Run the Streamlit Application

From the project root directory:

```powershell
poetry run python run_app.py
```

Open the following address in a browser:

http://localhost:8501

The application provides separate interfaces for analyzing manually submitted news text and article URLs.

### Run the FastAPI Server

```powershell
poetry run uvicorn fake_news_detector.api:app --reload
```

API documentation:

http://127.0.0.1:8000/docs

Available endpoints:

- `GET /` — API health check.
- `POST /predict` — Analyze submitted news text.
- `POST /predict-url` — Scrape and analyze an article URL.

## 11. Testing

The project uses Pytest for automated testing.

Run the test suite:

```powershell
poetry run pytest -v
```

The project currently contains nine automated tests covering:

- API homepage functionality.
- Text prediction endpoint.
- Empty text validation.
- URL prediction endpoint.
- Invalid article handling.
- Machine-learning prediction results.
- Invalid input handling.

**Latest test result:**

```text
9 passed, 1 warning
```

All nine automated tests passed successfully.

## 12. Windows Executable

The application is packaged using PyInstaller.

The executable is located at:

```text
dist/FakeNewsDetection/FakeNewsDetection.exe
```

Run the executable on Windows.

Keep the complete `FakeNewsDetection` distribution folder together because the executable depends on its packaged supporting files, browser resources, and environment configuration.

The `.env` file must be present alongside the executable for the Gemini and Google Fact Check integrations to access their API keys.

## 13. Limitations

- The machine-learning model is trained on a historical dataset.
- Machine-learning predictions are based on learned text patterns rather than independent factual verification.
- Gemini's assessment depends on the quality and availability of the evidence supplied to it.
- Google Fact Check can only return previously published matching fact-checks available through its database.
- Google News results provide additional context but do not automatically establish whether a claim is true.
- External API availability, quotas, and service errors can affect analysis.
- Some websites block automated scraping or return HTTP errors such as 401, 403, and 404.
- JavaScript-based websites may require browser automation for article extraction.
- The initial version focuses on English-language news.
- Model confidence is not the probability that an article is factually true.
- No automated system can guarantee that every news article will be classified correctly.

## 14. Future Improvements

- Expand the dataset with more recent and diverse news sources.
- Improve machine-learning generalization and evaluation.
- Improve claim extraction before sending information for verification.
- Integrate more reliable and diverse evidence sources.
- Improve website compatibility and scraping reliability.
- Explore more advanced natural-language-processing models.
- Add further automated tests for external API integrations.
- Improve the handling of temporary external API failures.

## 15. Academic Information

**Course:** Software Construction and Development

**Instructor:** Engr. Muhammad Umer Haroon

**Project:** Fake News Detection System

---

Developed for educational purposes.

The system provides automated news analysis using machine learning, artificial intelligence, and external information sources. Its assessments should not be treated as definitive proof that a news article or claim is true or false.