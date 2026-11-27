from typing import Any
from langchain_text_splitters import RecursiveCharacterTextSplitter


def build_article_text(article: dict[str, Any]) -> str:
    """
    Combines available article fields into a clean text block for chunking.
    """
    parts: list[str] = []

    title = (article.get("title") or "").strip()
    description = (article.get("description") or "").strip()
    content = (article.get("content") or "").strip()

    if title:
        parts.append(f"Title: {title}")
    if description and description.lower() not in title.lower():
        parts.append(description)
    if content and content.lower() not in (description or "").lower():
        parts.append(content)

    return "\n\n".join(parts).strip()


def chunk_articles(
    articles: list[dict[str, Any]],
    chunk_size: int = 500,
    chunk_overlap: int = 50,
) -> list[dict[str, Any]]:
    """
    Splits retrieved articles into ~500-character chunks using RecursiveCharacterTextSplitter.
    Preserves source metadata on every chunk.
    """
    if not articles:
        return []

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    chunks: list[dict[str, Any]] = []

    for article_idx, article in enumerate(articles):
        full_text = build_article_text(article)
        if not full_text:
            continue

        split_texts = splitter.split_text(full_text)

        for chunk_idx, chunk_text in enumerate(split_texts):
            cleaned_chunk = chunk_text.strip()
            if not cleaned_chunk:
                continue

            chunks.append(
                {
                    "text": cleaned_chunk,
                    "char_length": len(cleaned_chunk),
                    "article_index": article_idx,
                    "chunk_index": chunk_idx,
                    "title": article.get("title", ""),
                    "source": article.get("source", "Unknown"),
                    "url": article.get("url", ""),
                    "published_at": article.get("published_at", ""),
                }
            )

    return chunks