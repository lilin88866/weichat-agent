from __future__ import annotations

import json
import os
import sys
from dataclasses import dataclass
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
EVAL_CASES_PATH = PROJECT_ROOT / "evals" / "article_cases.jsonl"

FORBIDDEN_RICH_TEXT_MARKERS = [
    "[1]",
    "[2]",
    "href=\"#source-",
    "id=\"source-",
    "内容出处与获取方式",
    "参考来源",
    "配置来源匹配",
    "建议搜索关键词",
    "原始查询",
]


@dataclass(frozen=True)
class ArticleCase:
    id: str
    topic: str
    expected_keywords: list[str]
    source_url: str


def load_cases(path: Path = EVAL_CASES_PATH) -> list[ArticleCase]:
    cases: list[ArticleCase] = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        payload = json.loads(line)
        cases.append(
            ArticleCase(
                id=payload["id"],
                topic=payload["topic"],
                expected_keywords=list(payload.get("expected_keywords", [])),
                source_url=payload["source_url"],
            )
        )
        if not cases[-1].expected_keywords:
            raise ValueError(f"{path}:{line_number}: expected_keywords cannot be empty")
    return cases


def build_mock_article(case: ArticleCase) -> dict[str, object]:
    keywords = "、".join(case.expected_keywords)
    markdown = f"""
<section>
  <h2>{case.topic}</h2>
  <p>这篇文章用通俗方式解释 {keywords}，重点讲清楚从 demo 到工程落地时需要保留测试、评测和人工复核。</p>
  <figure>
    <img src="{case.source_url}/diagram.png" alt="{case.topic} 官方文档配图" />
    <figcaption>图片解释：这张图用于说明 {case.topic} 中的核心流程，配图应来自官方文档深层页面。</figcaption>
  </figure>
  <p>以下 demo 为 AI 生成的教学模拟，不是官方示例。</p>
  <pre style="background:#1e1e1e;color:#d4d4d4;padding:16px;border-radius:10px;overflow:auto;"><code>def run_eval_gate(article_html: str) -> bool:
    checks = [
        "&lt;section" in article_html,
        "&lt;pre" in article_html,
        "图片解释" in article_html,
    ]
    return all(checks)

print(run_eval_gate("&lt;section&gt;demo&lt;/section&gt;"))</code></pre>
</section>
""".strip()
    return {
        "topic": case.topic,
        "markdown": markdown,
        "source_urls": [f"来源 1：{case.topic}，{case.source_url}，官方文档，获取方式：eval 固定样例"],
        "risk_notes": ["demo 为 AI 生成，需人工验证", "来源链接需人工打开官方文档深层页面复核"],
    }


def validate_article_output(case: ArticleCase, output: dict[str, object]) -> list[str]:
    errors: list[str] = []
    markdown = str(output.get("markdown", ""))
    source_urls = output.get("source_urls")
    risk_notes = output.get("risk_notes")

    if "<section" not in markdown or "</section>" not in markdown:
        errors.append("markdown must contain WeChat-friendly <section> HTML")
    if "<pre" not in markdown or "<code" not in markdown:
        errors.append("markdown must contain a script demo in <pre><code>")
    if "#1e1e1e" not in markdown and "#0d1117" not in markdown:
        errors.append("demo block must use a VS Code-like dark background")
    if "<figure" not in markdown or "<figcaption" not in markdown or "图片解释" not in markdown:
        errors.append("markdown must contain a content-related image explanation")

    for marker in FORBIDDEN_RICH_TEXT_MARKERS:
        if marker in markdown:
            errors.append(f"markdown contains forbidden rich text marker: {marker}")

    for keyword in case.expected_keywords:
        if keyword not in markdown:
            errors.append(f"markdown missing expected keyword: {keyword}")

    if not isinstance(source_urls, list) or not source_urls:
        errors.append("source_urls must be a non-empty list")
    elif not any(case.source_url in str(source) for source in source_urls):
        errors.append("source_urls must include the case source URL")

    if not isinstance(risk_notes, list) or not any("AI 生成" in str(note) or "人工验证" in str(note) for note in risk_notes):
        errors.append("risk_notes must mention AI-generated demo or manual verification")

    return errors


def run_mock_eval() -> int:
    failures: list[str] = []
    for case in load_cases():
        output = build_mock_article(case)
        errors = validate_article_output(case, output)
        failures.extend(f"{case.id}: {error}" for error in errors)

    if failures:
        print("Article agent smoke eval failed:", file=sys.stderr)
        for failure in failures:
            print(f"- {failure}", file=sys.stderr)
        return 1

    print("Article agent smoke eval passed.")
    return 0


def main() -> int:
    if os.getenv("RUN_LLM_EVALS", "").lower() in {"1", "true", "yes"}:
        print(
            "RUN_LLM_EVALS is enabled, but this repository currently keeps CI evals in deterministic mock mode.",
            file=sys.stderr,
        )
        print("Unset RUN_LLM_EVALS or add a real model-backed evaluator before enabling this in CI.", file=sys.stderr)
        return 2
    return run_mock_eval()


if __name__ == "__main__":
    raise SystemExit(main())
