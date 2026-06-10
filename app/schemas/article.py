from datetime import datetime

from pydantic import BaseModel, Field, HttpUrl


class SourceArticle(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    url: HttpUrl | None = None
    summary: str | None = Field(default=None, max_length=2000)
    content: str | None = Field(default=None, max_length=12000)
    source: str = "今日头条科技榜"
    discovery_method: str = "用户手动输入"
    published_at: datetime | None = None
    heat_score: float | None = Field(default=None, ge=0)


class ArticleDraftRequest(BaseModel):
    topic: str | None = Field(default=None, max_length=200)
    sources: list[SourceArticle] = Field(default_factory=list)
    image_urls: list[str] = Field(default_factory=list)
    target_audience: str = "对 AI 和科技知识感兴趣的微信公众号读者"
    tone: str = "通俗、科普、教学型、克制营销"
    manual_notes: str | None = Field(default=None, max_length=3000)
    save_to_db: bool = True


class ArticleDraftResponse(BaseModel):
    id: str | None = None
    account_name: str
    topic: str
    relevance: str
    title_options: list[str]
    summary: str
    markdown: str
    cover_image_prompt: str
    image_urls: list[str] = Field(default_factory=list)
    image_rewrite_prompts: list[str] = Field(default_factory=list)
    tags: list[str]
    source_urls: list[str]
    risk_notes: list[str]
    similar_drafts: list[str] = Field(default_factory=list)


class StoredArticleDraft(ArticleDraftResponse):
    created_at: datetime
