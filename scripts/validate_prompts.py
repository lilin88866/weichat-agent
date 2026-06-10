from __future__ import annotations

import re
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from app.chains.article_draft import create_article_draft_prompt, load_article_draft_system_prompt  # noqa: E402
from app.chains.image_rewrite import create_image_rewrite_prompt, load_image_rewrite_system_prompt  # noqa: E402


PROMPT_DIR = PROJECT_ROOT / "app" / "prompts"
ARTICLE_EXPECTED_VARIABLES = {
    "account_name",
    "topic",
    "target_audience",
    "tone",
    "manual_notes",
    "sources",
    "content_sources",
    "image_urls",
}
IMAGE_REWRITE_EXPECTED_VARIABLES = {"account_name", "markdown", "image_urls"}


def validate_template_variables() -> list[str]:
    errors: list[str] = []
    article_prompt = create_article_draft_prompt()
    image_rewrite_prompt = create_image_rewrite_prompt()

    article_variables = set(article_prompt.input_variables)
    if article_variables != ARTICLE_EXPECTED_VARIABLES:
        errors.append(
            "article draft prompt variables mismatch: "
            f"expected {sorted(ARTICLE_EXPECTED_VARIABLES)}, got {sorted(article_variables)}"
        )

    image_variables = set(image_rewrite_prompt.input_variables)
    if image_variables != IMAGE_REWRITE_EXPECTED_VARIABLES:
        errors.append(
            "image rewrite prompt variables mismatch: "
            f"expected {sorted(IMAGE_REWRITE_EXPECTED_VARIABLES)}, got {sorted(image_variables)}"
        )

    return errors


def validate_prompt_formatting() -> list[str]:
    try:
        create_article_draft_prompt().format_messages(
            account_name="李林3229",
            topic="Agent CI/CD",
            target_audience="微信公众号读者",
            tone="通俗、科普、教学型",
            manual_notes="无",
            sources="暂无外部素材。",
            content_sources="配置来源 1\n名称：OpenAI Agents SDK\n链接：https://example.com",
            image_urls="暂无图片 URL。",
        )
        create_image_rewrite_prompt().format_messages(
            account_name="李林3229",
            markdown="<section><p>测试正文</p></section>",
            image_urls="https://example.com/image.png",
        )
    except Exception as exc:
        return [f"prompt formatting failed: {exc}"]
    return []


def validate_required_rules() -> list[str]:
    article_prompt = load_article_draft_system_prompt()
    image_prompt = load_image_rewrite_system_prompt()
    errors: list[str] = []

    required_article_fragments = [
        "微信",
        "正文文本",
        "来源链接",
        "风险提示",
        "demo",
        "VS Code",
        "官方文档",
        "图片解释",
    ]
    for fragment in required_article_fragments:
        if fragment not in article_prompt:
            errors.append(f"article draft prompt missing required rule fragment: {fragment}")

    required_image_fragments = ["更新后的正文文本", "配图改编提示词", "图片", "微信"]
    for fragment in required_image_fragments:
        if fragment not in image_prompt:
            errors.append(f"image rewrite prompt missing required rule fragment: {fragment}")

    return errors


def validate_no_conflicting_citation_rules() -> list[str]:
    errors: list[str] = []
    for path in sorted(PROMPT_DIR.rglob("*.md")):
        for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            if "[1]" not in line and "href=\"#source-" not in line and "id=\"source-" not in line:
                continue
            if re.search(r"(不要|不能|禁止|不可以|例如不要|must not)", line, re.IGNORECASE):
                continue
            errors.append(
                f"{path.relative_to(PROJECT_ROOT)}:{line_number}: citation marker appears outside a prohibition rule"
            )
    return errors


def main() -> int:
    errors = [
        *validate_template_variables(),
        *validate_prompt_formatting(),
        *validate_required_rules(),
        *validate_no_conflicting_citation_rules(),
    ]
    if errors:
        print("Prompt validation failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    print("Prompt validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
