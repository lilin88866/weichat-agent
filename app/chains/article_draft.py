from pathlib import Path

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda
from langchain_openai import ChatOpenAI

from app.core.config import get_settings


PROMPT_PATH = Path(__file__).resolve().parents[1] / "prompts" / "article_draft.md"
DEMO_PROMPT_PATH = Path(__file__).resolve().parents[1] / "prompts" / "openai_demo_prompt.md"
SHARED_PROMPT_DIR = Path(__file__).resolve().parents[1] / "prompts" / "shared"


ARTICLE_PROMPT_PARTS = [
    SHARED_PROMPT_DIR / "base_rules.md",
    SHARED_PROMPT_DIR / "source_policy.md",
    SHARED_PROMPT_DIR / "wechat_html.md",
    SHARED_PROMPT_DIR / "xiaolin_style.md",
    SHARED_PROMPT_DIR / "demo_rules.md",
    SHARED_PROMPT_DIR / "vscode_demo_style.md",
    SHARED_PROMPT_DIR / "media_rules.md",
    PROMPT_PATH,
]


def load_article_draft_system_prompt() -> str:
    article_prompt = "\n\n".join(path.read_text(encoding="utf-8").strip() for path in ARTICLE_PROMPT_PARTS)
    if not DEMO_PROMPT_PATH.exists():
        return article_prompt
    demo_prompt = DEMO_PROMPT_PATH.read_text(encoding="utf-8").strip()
    return f"{article_prompt}\n\n{demo_prompt}"


def create_article_draft_prompt() -> ChatPromptTemplate:
    return ChatPromptTemplate.from_messages(
        [
            ("system", load_article_draft_system_prompt()),
            (
                "human",
                """
选题：{topic}
目标读者：{target_audience}
写作风格：{tone}
人工补充要求：{manual_notes}

素材：
{sources}

默认主流内容源：
{content_sources}

图片 URL 列表：
{image_urls}
""".strip(),
            ),
        ]
    )


def create_qwen_llm() -> ChatOpenAI:
    settings = get_settings()
    if not settings.qwen_api_key or settings.qwen_api_key.startswith("your_"):
        raise RuntimeError("QWEN_API_KEY is required to generate article drafts")

    return ChatOpenAI(
        api_key=settings.qwen_api_key,
        base_url=settings.qwen_base_url,
        model=settings.qwen_model,
        temperature=0.5,
    )


def create_article_draft_chain():
    return create_article_draft_prompt() | create_qwen_llm() | StrOutputParser()


async def invoke_article_draft_chain(payload: dict):
    payload.setdefault("image_urls", "暂无图片 URL。")
    chain = create_article_draft_chain()
    return await chain.ainvoke(payload)


article_draft_runnable = RunnableLambda(invoke_article_draft_chain)
