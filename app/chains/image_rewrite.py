from pathlib import Path

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

from app.chains.article_draft import create_qwen_llm


PROMPT_PATH = Path(__file__).resolve().parents[1] / "prompts" / "image_rewrite_prompt.md"
SHARED_PROMPT_DIR = Path(__file__).resolve().parents[1] / "prompts" / "shared"


IMAGE_REWRITE_PROMPT_PARTS = [
    SHARED_PROMPT_DIR / "base_rules.md",
    SHARED_PROMPT_DIR / "wechat_html.md",
    SHARED_PROMPT_DIR / "media_rules.md",
    PROMPT_PATH,
]


def load_image_rewrite_system_prompt() -> str:
    return "\n\n".join(path.read_text(encoding="utf-8").strip() for path in IMAGE_REWRITE_PROMPT_PARTS)


def create_image_rewrite_prompt() -> ChatPromptTemplate:
    return ChatPromptTemplate.from_messages(
        [
            ("system", load_image_rewrite_system_prompt()),
            (
                "human",
                """
文章正文：
{markdown}

图片 URL 列表：
{image_urls}
""".strip(),
            ),
        ]
    )


def create_image_rewrite_chain():
    return create_image_rewrite_prompt() | create_qwen_llm() | StrOutputParser()
