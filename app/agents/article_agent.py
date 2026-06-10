import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.chains.article_draft import create_article_draft_chain, load_article_draft_system_prompt
from app.chains.image_rewrite import create_image_rewrite_chain
from app.core.config import get_settings
from app.db.mongodb import get_database
from app.schemas.article import ArticleDraftRequest, ArticleDraftResponse
from app.services.vector_search import embed_text, find_similar_drafts


SECTION_TITLES = {
    "选题相关性": "relevance",
    "标题候选": "title_options",
    "摘要": "summary",
    "正文文本": "markdown",
    "封面图提示词": "cover_image_prompt",
    "标签": "tags",
    "来源链接": "source_urls",
    "风险提示": "risk_notes",
}

IMAGE_REWRITE_SECTION_TITLES = {
    "更新后的正文文本": "markdown",
    "配图改编提示词": "image_rewrite_prompts",
}

STRATEGY_DIR = Path(__file__).resolve().parents[1] / "strategy"
CONTENT_SOURCES_PATH = STRATEGY_DIR / "content_sources.json"
AGENT_OFFICIAL_DOCS_PATH = STRATEGY_DIR / "agent_official_docs.json"


def prompt_version_hash() -> str:
    prompt = load_article_draft_system_prompt()
    return hashlib.sha256(prompt.encode("utf-8")).hexdigest()[:12]


def section_completeness(raw_draft: str) -> dict[str, bool]:
    sections = split_sections(raw_draft)
    return {title: bool(sections.get(title)) for title in SECTION_TITLES}


def write_model_debug_log(event: dict[str, Any]) -> None:
    settings = get_settings()
    if not settings.model_debug:
        return

    try:
        log_dir = Path(settings.model_debug_log_dir)
        log_dir.mkdir(parents=True, exist_ok=True)
        log_path = log_dir / f"{datetime.now(timezone.utc).date().isoformat()}.jsonl"
        payload = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            **event,
        }
        with log_path.open("a", encoding="utf-8") as file:
            file.write(json.dumps(payload, ensure_ascii=False) + "\n")
    except Exception:
        return


def format_sources(request: ArticleDraftRequest) -> str:
    if not request.sources:
        return "暂无外部素材。请基于选题生成通用科普草稿，并明确提示需要补充来源。"

    formatted_sources = []
    for index, source in enumerate(request.sources, start=1):
        parts = [
            f"来源 {index}",
            f"标题：{source.title}",
            f"来源：{source.source}",
            f"获取方式：{source.discovery_method}",
        ]
        if source.url:
            parts.append(f"链接：{source.url}")
        if source.summary:
            parts.append(f"摘要：{source.summary}")
        if source.content:
            parts.append(f"正文片段：{source.content}")
        if source.heat_score is not None:
            parts.append(f"热度：{source.heat_score}")
        formatted_sources.append("\n".join(parts))
    return "\n\n".join(formatted_sources)


def load_strategy_sources(path: Path, source_file: str) -> list[dict[str, Any]]:
    try:
        sources = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return []
    if not isinstance(sources, list):
        return []
    normalized_sources = []
    for source in sources:
        if isinstance(source, dict):
            normalized_sources.append({**source, "source_file": source_file})
    return normalized_sources


def load_content_sources() -> list[dict[str, Any]]:
    return [
        *load_strategy_sources(AGENT_OFFICIAL_DOCS_PATH, "app/strategy/agent_official_docs.json"),
        *load_strategy_sources(CONTENT_SOURCES_PATH, "app/strategy/content_sources.json"),
    ]


def source_search_keywords(topic: str, source: dict[str, Any]) -> str:
    source_topics = [str(item) for item in source.get("topics", [])]
    matched_topics = [
        item
        for item in source_topics
        if item.lower() in topic.lower() or item.lower().replace(" ", "") in topic.lower().replace(" ", "")
    ]
    base_keywords = [topic.strip()] if topic.strip() else []
    keywords = [*base_keywords, *matched_topics]
    if not keywords:
        keywords = source_topics[:3]
    return " / ".join(dict.fromkeys(keyword for keyword in keywords if keyword))


def source_related_urls(source: dict[str, Any]) -> str:
    related_urls = [str(item) for item in source.get("related_urls", []) if item]
    if not related_urls:
        return "无"
    return " / ".join(related_urls[:4])


def source_match_reason(topic: str, source: dict[str, Any]) -> str:
    category = source.get("category", "")
    if any(word in topic.lower() for word in ["代码", "code", "coding", "codex", "cursor"]):
        if category == "coding_agent":
            return "选题包含代码 Agent / coding 相关关键词，匹配 coding_agent 类来源。"
    if any(word in topic.lower() for word in ["rag", "知识库", "检索"]):
        if category == "rag_agent":
            return "选题包含 RAG / 知识库 / 检索相关关键词，匹配 rag_agent 类来源。"
    return f"根据选题“{topic}”与来源主题、用途描述进行配置匹配。"


def select_config_sources(topic: str, limit: int = 3) -> list[dict[str, Any]]:
    topic_lower = topic.lower()
    sources = load_content_sources()

    def score(source: dict[str, Any]) -> tuple[int, int]:
        haystack = " ".join(
            [
                str(source.get("name", "")),
                str(source.get("category", "")),
                str(source.get("use_for", "")),
                " ".join(source.get("topics", [])),
            ]
        ).lower()
        keyword_score = sum(1 for keyword in topic_lower.split() if keyword and keyword in haystack)
        if any(word in topic_lower for word in ["代码", "code", "coding", "codex", "cursor"]):
            keyword_score += 2 if source.get("category") == "coding_agent" else 0
        if any(word in topic_lower for word in ["rag", "知识库", "检索"]):
            keyword_score += 2 if source.get("category") == "rag_agent" else 0
        return keyword_score, -int(source.get("priority", 99))

    ranked = sorted(sources, key=score, reverse=True)
    return ranked[:limit]


def config_source_urls(topic: str) -> list[str]:
    urls = []
    for index, source in enumerate(select_config_sources(topic), start=1):
        urls.append(
            f"配置来源 {index}：{source.get('name')}，具体链接：{source.get('url')}，"
            f"匹配原因：{source_match_reason(topic, source)}，"
            f"建议搜索关键词：{source_search_keywords(topic, source)}，"
            f"获取方式：{source.get('source_file', 'app/strategy/content_sources.json')} 配置匹配"
        )
    return urls


def format_content_sources_for_prompt(topic: str) -> str:
    selected_sources = select_config_sources(topic)
    if not selected_sources:
        return "暂无默认内容源配置。"
    lines = []
    for index, source in enumerate(selected_sources, start=1):
        topics = ", ".join(source.get("topics", []))
        lines.append(
            "\n".join(
                [
                    f"配置来源 {index}",
                    f"名称：{source.get('name')}",
                    f"链接：{source.get('url')}",
                    f"相关链接：{source_related_urls(source)}",
                    f"类别：{source.get('category')}",
                    f"提供方：{source.get('provider', '未标注')}",
                    f"是否官方来源：{'是' if source.get('official') else '未标注'}",
                    f"主题：{topics}",
                    f"用途：{source.get('use_for')}",
                    f"前沿价值：{source.get('why_frontier', '未标注')}",
                    f"代码 demo 优先参考：{'是' if source.get('demo_priority') else '否'}",
                    f"匹配原因：{source_match_reason(topic, source)}",
                    f"建议搜索关键词：{source_search_keywords(topic, source)}",
                    f"获取方式：{source.get('source_file', 'app/strategy/content_sources.json')} 配置匹配",
                ]
            )
        )
    return "\n\n".join(lines)


def infer_topic(request: ArticleDraftRequest) -> str:
    if request.topic:
        return request.topic
    if request.sources:
        return request.sources[0].title
    return "AI 科技科普选题"


def split_sections(text: str) -> dict[str, str]:
    sections: dict[str, list[str]] = {}
    current_title: str | None = None

    for line in text.splitlines():
        normalized = line.strip().removeprefix("##").strip()
        if normalized in SECTION_TITLES:
            current_title = normalized
            sections[current_title] = []
            continue
        if current_title:
            sections[current_title].append(line)

    return {title: "\n".join(lines).strip() for title, lines in sections.items()}


def parse_list(value: str) -> list[str]:
    items = []
    for line in value.splitlines():
        cleaned = line.strip().removeprefix("-").strip()
        if cleaned:
            items.append(cleaned)
    return items


def format_image_urls(image_urls: list[str]) -> str:
    if not image_urls:
        return "暂无图片 URL。"
    return "\n".join(f"{index}. {url}" for index, url in enumerate(image_urls, start=1))


def split_image_rewrite_sections(text: str) -> dict[str, str]:
    sections: dict[str, list[str]] = {}
    current_title: str | None = None

    for line in text.splitlines():
        normalized = line.strip().removeprefix("##").strip()
        if normalized in IMAGE_REWRITE_SECTION_TITLES:
            current_title = normalized
            sections[current_title] = []
            continue
        if current_title:
            sections[current_title].append(line)

    return {title: "\n".join(lines).strip() for title, lines in sections.items()}


def parse_image_rewrite_prompts(value: str) -> list[str]:
    prompts: list[str] = []
    current: list[str] = []
    for line in value.splitlines():
        cleaned = line.strip()
        if cleaned.startswith("图片 URL：") and current:
            prompts.append("\n".join(current).strip())
            current = [cleaned]
            continue
        if cleaned:
            current.append(cleaned)
    if current:
        prompts.append("\n".join(current).strip())
    return prompts


def fallback_source_urls(request: ArticleDraftRequest) -> list[str]:
    source_urls = []
    for index, source in enumerate(request.sources, start=1):
        if source.url:
            source_urls.append(
                f"来源 {index}：{source.title}，{source.url}，{source.source}，获取方式：{source.discovery_method}"
            )
    if source_urls:
        return source_urls
    return config_source_urls(infer_topic(request))


def is_missing_source_entry(value: str) -> bool:
    return "暂无" in value or "建议人工补充" in value or "无外部" in value


def merge_source_urls(generated_source_urls: list[str], fallback_urls: list[str]) -> list[str]:
    merged: list[str] = []
    seen = set()
    for item in [*fallback_urls, *generated_source_urls]:
        if not item or is_missing_source_entry(item):
            continue
        if item in seen:
            continue
        seen.add(item)
        merged.append(item)
    return merged


def build_source_attribution_block(source_urls: list[str]) -> str:
    if not source_urls:
        return "\n\n内容出处与获取方式：\n暂无外部来源链接，建议人工补充和确认。"
    lines = ["内容出处与获取方式："]
    for index, source_url in enumerate(source_urls, start=1):
        if f'id="source-{index}"' in source_url:
            lines.append(source_url)
        else:
            lines.append(f'<a id="source-{index}"></a>{source_url}')
    return "\n\n" + "\n".join(lines)


def default_source_marker(source_urls: list[str]) -> str:
    if source_urls:
        return '<a href="#source-1">[1]</a>'
    return "待核实"


def normalize_inline_source_markers(text: str) -> str:
    def replace_parenthesized(match: re.Match[str]) -> str:
        source_index = match.group(1) or match.group(2)
        return f'（<a href="#source-{source_index}">[{source_index}]</a>）'

    def replace_inline(match: re.Match[str]) -> str:
        source_index = match.group(1) or match.group(2)
        return f'<a href="#source-{source_index}">[{source_index}]</a>'

    marker_pattern = r'(?:<a href="#source-(\d+)">(?:配置来源|来源)\s*\d+</a>|(?:配置来源|来源)\s*(\d+))'
    text = re.sub(
        rf"（参考来源：{marker_pattern}(?:；[^）]*)?）",
        replace_parenthesized,
        text,
    )
    return re.sub(
        rf"参考来源：{marker_pattern}(?:；[^。\n]*)?。?",
        replace_inline,
        text,
    )


def line_needs_source_marker(line: str) -> bool:
    stripped = line.strip()
    if len(stripped) < 28:
        return False
    if "参考来源：" in stripped or 'href="#source-' in stripped or "内容出处与获取方式" in stripped:
        return False
    if is_code_like_line(line):
        return False
    excluded_prefixes = (
        "配图：",
        "图片链接：",
        "图片来源：",
        "来源 ",
        "标签",
        "风险提示",
    )
    return not stripped.startswith(excluded_prefixes)


def is_code_like_line(line: str) -> bool:
    stripped = line.strip()
    code_prefixes = (
        "import ",
        "from ",
        "def ",
        "class ",
        "if ",
        "elif ",
        "else:",
        "for ",
        "while ",
        "try:",
        "except ",
        "with ",
        "return ",
        "raise ",
        "print(",
        "async def ",
        "await ",
    )
    if stripped.startswith(code_prefixes):
        return True
    if line.startswith(("    ", "\t")):
        return True
    return bool(re.match(r"^[a-zA-Z_][a-zA-Z0-9_]*\s*=", stripped))


def ensure_paragraph_source_markers(text: str, source_urls: list[str]) -> str:
    marker = default_source_marker(source_urls)
    lines = []
    in_code_block = False
    for line in text.splitlines():
        if line.strip().startswith("```"):
            in_code_block = not in_code_block
            continue
        if in_code_block:
            lines.append(line)
            continue
        if line_needs_source_marker(line):
            lines.append(f"{line.rstrip()}（{marker}）")
        else:
            lines.append(line)
    return "\n".join(lines)


def strip_rich_text_source_artifacts(text: str) -> str:
    cleaned = text
    for marker in ("内容出处与获取方式：", "内容出处与获取方式:", "来源链接：", "来源链接:"):
        if marker in cleaned:
            cleaned = cleaned.split(marker, 1)[0]
    cleaned = re.sub(r'<a\s+href="#source-\d+">\[\d+\]</a>', "", cleaned)
    cleaned = re.sub(r'<a\s+id="source-\d+"></a>[^<\n]*(?:\n|$)', "", cleaned)
    cleaned = re.sub(r"（\s*\[\d+\]\s*）", "", cleaned)
    cleaned = re.sub(r"\[\d+\]", "", cleaned)
    cleaned = re.sub(r"（\s*参考来源：[^）]*）", "", cleaned)
    cleaned = re.sub(r"参考来源：[^。\n]*。?", "", cleaned)
    cleaned = re.sub(r"配置来源匹配[^。\n]*。?", "", cleaned)
    cleaned = re.sub(r"建议搜索关键词[:：][^。\n<]*", "", cleaned)
    return cleaned.strip()


def ensure_source_attribution(text: str, source_urls: list[str]) -> str:
    return strip_rich_text_source_artifacts(text)


def build_response(
    request: ArticleDraftRequest,
    raw_draft: str,
    similar_drafts: list[str],
    draft_id: str | None = None,
) -> ArticleDraftResponse:
    settings = get_settings()
    sections = split_sections(raw_draft)
    topic = infer_topic(request)

    source_urls = merge_source_urls(
        parse_list(sections.get("来源链接", "")),
        fallback_source_urls(request),
    )
    markdown = sections.get("正文文本", raw_draft)

    return ArticleDraftResponse(
        id=draft_id,
        account_name=settings.wechat_account_name,
        topic=topic,
        relevance=sections.get("选题相关性", "待人工确认是否符合 AI 教科类定位。"),
        title_options=parse_list(sections.get("标题候选", "")) or [topic],
        summary=sections.get("摘要", ""),
        markdown=ensure_source_attribution(markdown, source_urls),
        cover_image_prompt=sections.get("封面图提示词", ""),
        image_urls=request.image_urls,
        image_rewrite_prompts=[],
        tags=parse_list(sections.get("标签", "")),
        source_urls=source_urls,
        risk_notes=parse_list(sections.get("风险提示", "")),
        similar_drafts=similar_drafts,
    )


async def save_draft(response: ArticleDraftResponse) -> str:
    document: dict[str, Any] = response.model_dump()
    document["created_at"] = datetime.now(timezone.utc)
    embedding = await embed_text(f"{response.topic}\n{response.summary}\n{response.markdown[:2000]}")
    if embedding is not None:
        document["embedding"] = embedding

    result = await get_database()["article_drafts"].insert_one(document)
    return str(result.inserted_id)


async def generate_article_draft(request: ArticleDraftRequest) -> ArticleDraftResponse:
    topic = infer_topic(request)
    similar_drafts = await find_similar_drafts(topic)
    selected_sources = select_config_sources(topic)
    chain = create_article_draft_chain()
    raw_draft = await chain.ainvoke(
        {
            "account_name": get_settings().wechat_account_name,
            "topic": topic,
            "target_audience": request.target_audience,
            "tone": request.tone,
            "manual_notes": request.manual_notes or "无",
            "sources": format_sources(request),
            "content_sources": format_content_sources_for_prompt(topic),
            "image_urls": format_image_urls(request.image_urls),
        }
    )
    write_model_debug_log(
        {
            "event": "article_draft_model_output",
            "prompt_version_hash": prompt_version_hash(),
            "topic": topic,
            "matched_sources": [
                {
                    "name": source.get("name"),
                    "url": source.get("url"),
                    "source_file": source.get("source_file"),
                    "demo_priority": source.get("demo_priority"),
                }
                for source in selected_sources
            ],
            "image_url_count": len(request.image_urls),
            "raw_output_length": len(raw_draft),
            "section_completeness": section_completeness(raw_draft),
        }
    )
    response = build_response(request, raw_draft, similar_drafts)

    if response.image_urls:
        try:
            image_rewrite_chain = create_image_rewrite_chain()
            raw_image_rewrite = await image_rewrite_chain.ainvoke(
                {
                    "account_name": response.account_name,
                    "markdown": response.markdown,
                    "image_urls": format_image_urls(response.image_urls),
                }
            )
            image_sections = split_image_rewrite_sections(raw_image_rewrite)
            rewritten_markdown = image_sections.get("更新后的正文文本")
            if rewritten_markdown:
                response.markdown = ensure_source_attribution(rewritten_markdown, response.source_urls)
            response.image_rewrite_prompts = parse_image_rewrite_prompts(
                image_sections.get("配图改编提示词", "")
            )
        except Exception as exc:
            response.risk_notes.append(f"配图改编失败，已保留原始正文：{exc}")

    if request.save_to_db:
        draft_id = await save_draft(response)
        response.id = draft_id

    return response
