from typing import Any

from bson import ObjectId
from fastapi import APIRouter, HTTPException, Query, status

from app.agents.article_agent import generate_article_draft
from app.db.mongodb import get_database
from app.schemas.article import ArticleDraftRequest, ArticleDraftResponse, StoredArticleDraft

router = APIRouter(prefix="/agent/articles", tags=["article-agent"])


def serialize_draft(document: dict[str, Any]) -> dict[str, Any]:
    document = dict(document)
    document["id"] = str(document.pop("_id"))
    document.pop("embedding", None)
    return document


def parse_object_id(draft_id: str) -> ObjectId:
    if not ObjectId.is_valid(draft_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid draft id",
        )
    return ObjectId(draft_id)


@router.post("/draft", response_model=ArticleDraftResponse)
async def create_article_draft(payload: ArticleDraftRequest) -> ArticleDraftResponse:
    try:
        return await generate_article_draft(payload)
    except RuntimeError as exc:
        if "QWEN_API_KEY" in str(exc):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="QWEN_API_KEY is missing. Please set it in .env and restart the server.",
            ) from exc
        raise


@router.get("/drafts", response_model=list[StoredArticleDraft])
async def list_article_drafts(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
) -> list[dict[str, Any]]:
    cursor = (
        get_database()["article_drafts"]
        .find({}, {"embedding": 0})
        .sort("created_at", -1)
        .skip(skip)
        .limit(limit)
    )
    documents = await cursor.to_list(length=limit)
    return [serialize_draft(document) for document in documents]


@router.delete("/drafts")
async def clear_article_drafts() -> dict[str, int]:
    result = await get_database()["article_drafts"].delete_many({})
    return {"deleted_count": result.deleted_count}


@router.get("/drafts/{draft_id}", response_model=StoredArticleDraft)
async def get_article_draft(draft_id: str) -> dict[str, Any]:
    document = await get_database()["article_drafts"].find_one(
        {"_id": parse_object_id(draft_id)},
        {"embedding": 0},
    )
    if document is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Draft not found",
        )
    return serialize_draft(document)
