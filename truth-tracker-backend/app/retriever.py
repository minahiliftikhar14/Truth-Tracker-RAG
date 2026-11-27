import os
from pathlib import Path
from typing import Any

import requests
from dotenv import load_dotenv

# Load .env from truth-tracker-backend/.env regardless of current working directory
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

NEWSAPI_EVERYTHING_URL = "https://newsapi.org/v2/everything"


def fetch_news_articles(query: str, max_articles: int = 10, language: str = "en") -> list[dict[str, Any]]:
    """
    Fetches 5-10 relevant news articles from NewsAPI (/v2/everything) for a given query.
    Returns a clean list of article dictionaries.
    """
    cleaned_query = (query or "").strip()
    if not cleaned_query:
        raise ValueError("Search query cannot be empty.")

    api_key = os.getenv("NEWSAPI_KEY", "").strip()
    if not api_key:
        raise RuntimeError("NEWSAPI_KEY is missing. Add it to truth-tracker-backend/.env.")

    # Keep requested article count between 5 and 10 as specified for Component 2
    page_size = max(5, min(int(max_articles), 10))

    params = {
        "q": cleaned_query,
        "pageSize": page_size,
        "sortBy": "relevancy",
        "language": language,
        "apiKey": api_key,
    }

    response = requests.get(NEWSAPI_EVERYTHING_URL, params=params, timeout=15)
    payload = response.json()

    if response.status_code != 200 or payload.get("status") != "ok":
        message = payload.get("message", f"NewsAPI request failed with status {response.status_code}")
        raise RuntimeError(f"NewsAPI error: {message}")

    raw_articles = payload.get("articles") or []
    articles: list[dict[str, Any]] = []

    for item in raw_articles[:page_size]:
        title = (item.get("title") or "").strip()
        description = (item.get("description") or "").strip()
        content = (item.get("content") or "").strip()
        url = (item.get("url") or "").strip()
        source_name = ((item.get("source") or {}).get("name") or "Unknown").strip()
        published_at = (item.get("publishedAt") or "").strip()

        # Skip removed/empty placeholder articles if any
        if title.lower() == "[removed]" and not description and not content:
            continue

        articles.append(
            {
                "title": title,
                "description": description,
                "content": content,
                "url": url,
                "source": source_name,
                "published_at": published_at,
            }
        )

    return articles