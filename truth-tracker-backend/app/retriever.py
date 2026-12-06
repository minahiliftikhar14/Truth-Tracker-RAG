import os
from pathlib import Path
from typing import Any

import requests
from dotenv import load_dotenv

# Load .env from truth-tracker-backend/.env regardless of current working directory
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

NEWSAPI_EVERYTHING_URL = "https://newsapi.org/v2/everything"
GNEWS_SEARCH_URL = "https://gnews.io/api/v4/search"


def _clamp_article_count(max_articles: int) -> int:
    """Keep requested article count between 5 and 10 as specified for Component 2."""
    return max(5, min(int(max_articles), 10))


def _fetch_from_newsapi(query: str, page_size: int, language: str) -> list[dict[str, Any]]:
    api_key = os.getenv("NEWSAPI_KEY", "").strip()
    if not api_key:
        raise RuntimeError("NEWSAPI_KEY is missing in truth-tracker-backend/.env.")

    params = {
        "q": query,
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


def _fetch_from_gnews(query: str, page_size: int, language: str) -> list[dict[str, Any]]:
    api_key = os.getenv("GNEWS_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("GNEWS_API_KEY is missing in truth-tracker-backend/.env.")

    params = {
        "q": query,
        "max": page_size,
        "lang": language,
        "apikey": api_key,
    }

    response = requests.get(GNEWS_SEARCH_URL, params=params, timeout=15)
    payload = response.json()

    if response.status_code != 200 or "articles" not in payload:
        errors = payload.get("errors") or payload.get("message") or f"GNews request failed with status {response.status_code}"
        raise RuntimeError(f"GNews error: {errors}")

    raw_articles = payload.get("articles") or []
    articles: list[dict[str, Any]] = []

    for item in raw_articles[:page_size]:
        title = (item.get("title") or "").strip()
        description = (item.get("description") or "").strip()
        content = (item.get("content") or "").strip()
        url = (item.get("url") or "").strip()
        source_name = ((item.get("source") or {}).get("name") or "Unknown").strip()
        published_at = (item.get("publishedAt") or "").strip()

        if not title and not description and not content:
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


def fetch_news_articles(query: str, max_articles: int = 10, language: str = "en") -> list[dict[str, Any]]:
    """
    Fetches 5-10 relevant news articles from NewsAPI first, and automatically
    falls back to GNews API if NewsAPI fails or returns no articles.
    """
    cleaned_query = (query or "").strip()
    if not cleaned_query:
        raise ValueError("Search query cannot be empty.")

    page_size = _clamp_article_count(max_articles)
    primary_error: Exception | None = None

    try:
        articles = _fetch_from_newsapi(cleaned_query, page_size=page_size, language=language)
        if articles:
            return articles
    except Exception as exc:
        primary_error = exc

    # Fallback to GNews when NewsAPI fails or returns empty results
    try:
        return _fetch_from_gnews(cleaned_query, page_size=page_size, language=language)
    except Exception as fallback_exc:
        if primary_error is not None:
            raise RuntimeError(
                f"Both primary and fallback news providers failed. "
                f"NewsAPI error: {primary_error} | GNews error: {fallback_exc}"
            ) from fallback_exc
        raise


if __name__ == "__main__":
    sample_articles = fetch_news_articles("State Bank policy rate Pakistan", max_articles=6, language="en")
    print(f"Fetched {len(sample_articles)} articles:")
    for idx, art in enumerate(sample_articles, start=1):
        print(f"{idx}. [{art['source']}] {art['title']}")