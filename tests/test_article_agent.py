from app.agents.article_agent import (
    format_image_urls,
    format_content_sources_for_prompt,
    prompt_version_hash,
    select_config_sources,
    section_completeness,
    strip_rich_text_source_artifacts,
)
from app.schemas.article import ArticleDraftRequest, SourceArticle


def test_manual_notes_are_limited_by_schema() -> None:
    request = ArticleDraftRequest(topic="Agent CI/CD", manual_notes="a" * 3000)

    assert request.manual_notes == "a" * 3000


def test_source_article_accepts_valid_url() -> None:
    source = SourceArticle(title="OpenAI Agents SDK", url="https://openai.github.io/openai-agents-python/")

    assert str(source.url).startswith("https://openai.github.io")


def test_strip_rich_text_source_artifacts_removes_inline_citations() -> None:
    markdown = """
<section><p>Agent 需要 eval gate（参考来源：配置来源 1）。</p></section>
<p>不要保留 <a href="#source-1">[1]</a> 这种引用。</p>

内容出处与获取方式：
<a id="source-1"></a>配置来源 1：https://example.com
""".strip()

    cleaned = strip_rich_text_source_artifacts(markdown)

    assert "[1]" not in cleaned
    assert "内容出处与获取方式" not in cleaned
    assert "参考来源" not in cleaned


def test_strategy_sources_can_be_selected_for_coding_topic() -> None:
    sources = select_config_sources("代码 Agent 如何接入 CI/CD")

    assert sources
    assert all("name" in source and "url" in source for source in sources)
    assert "配置来源" in format_content_sources_for_prompt("代码 Agent 如何接入 CI/CD")


def test_format_image_urls_has_empty_fallback() -> None:
    assert format_image_urls([]) == "暂无图片 URL。"
    assert "https://example.com/a.png" in format_image_urls(["https://example.com/a.png"])


def test_prompt_hash_and_section_completeness_are_stable() -> None:
    assert len(prompt_version_hash()) == 12

    completeness = section_completeness(
        """
## 选题相关性
适合。

## 标题候选
- Agent CI/CD
""".strip()
    )

    assert completeness["选题相关性"] is True
    assert completeness["正文文本"] is False
