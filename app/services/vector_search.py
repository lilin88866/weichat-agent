from math import sqrt

from langchain_openai import OpenAIEmbeddings

from app.core.config import get_settings
from app.db.mongodb import get_database


def cosine_similarity(left: list[float], right: list[float]) -> float:
    numerator = sum(a * b for a, b in zip(left, right, strict=False))
    left_norm = sqrt(sum(a * a for a in left))
    right_norm = sqrt(sum(b * b for b in right))
    if left_norm == 0 or right_norm == 0:
        return 0.0
    return numerator / (left_norm * right_norm)


async def embed_text(text: str) -> list[float] | None:
    settings = get_settings()
    if not settings.openai_api_key or settings.openai_api_key.startswith("your_"):
        return None

    embeddings = OpenAIEmbeddings(
        api_key=settings.openai_api_key,
        model=settings.openai_embedding_model,
    )
    try:
        return await embeddings.aembed_query(text)
    except Exception:
        # Embeddings are optional. If OpenAI is unreachable or not configured,
        # skip similarity search and continue generating the article draft.
        return None


async def find_similar_drafts(text: str, limit: int = 3) -> list[str]:
    query_embedding = await embed_text(text)
    if query_embedding is None:
        return []

    cursor = get_database()["article_drafts"].find(
        {"embedding": {"$exists": True}},
        {"topic": 1, "title_options": 1, "embedding": 1},
    )
    candidates = await cursor.to_list(length=200)
    scored = [
        (
            cosine_similarity(query_embedding, document["embedding"]),
            document,
        )
        for document in candidates
    ]
    scored.sort(key=lambda item: item[0], reverse=True)

    similar: list[str] = []
    for score, document in scored[:limit]:
        titles = document.get("title_options") or []
        title = titles[0] if titles else document.get("topic", "未命名草稿")
        similar.append(f"{title} (similarity={score:.3f})")
    return similar
