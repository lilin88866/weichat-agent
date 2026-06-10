from app.chains.article_draft import create_article_draft_prompt, load_article_draft_system_prompt
from app.chains.image_rewrite import create_image_rewrite_prompt, load_image_rewrite_system_prompt


def test_article_prompt_loads_shared_rules() -> None:
    prompt = load_article_draft_system_prompt()

    assert "微信" in prompt
    assert "demo" in prompt.lower()
    assert "VS Code" in prompt
    assert "图片" in prompt


def test_article_prompt_formats_without_unexpected_template_variables() -> None:
    formatted = create_article_draft_prompt().format_messages(
        account_name="李林3229",
        topic="Agent CI/CD",
        target_audience="微信公众号读者",
        tone="通俗",
        manual_notes="无",
        sources="暂无外部素材。",
        content_sources="配置来源 1\n名称：OpenAI Agents SDK",
        image_urls="暂无图片 URL。",
    )

    assert formatted
    assert "Agent CI/CD" in formatted[-1].content


def test_image_rewrite_prompt_formats() -> None:
    formatted = create_image_rewrite_prompt().format_messages(
        account_name="李林3229",
        markdown="<section><p>示例正文</p></section>",
        image_urls="https://example.com/image.png",
    )

    assert "示例正文" in formatted[-1].content
    assert "图片" in load_image_rewrite_system_prompt()
