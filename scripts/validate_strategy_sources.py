from __future__ import annotations

import json
import sys
from pathlib import Path
from urllib.parse import urlparse


PROJECT_ROOT = Path(__file__).resolve().parents[1]
STRATEGY_DIR = PROJECT_ROOT / "app" / "strategy"
CONTENT_SOURCES_PATH = STRATEGY_DIR / "content_sources.json"
AGENT_OFFICIAL_DOCS_PATH = STRATEGY_DIR / "agent_official_docs.json"

COMMON_REQUIRED_FIELDS = {"name", "url", "category", "topics", "priority", "use_for"}
OFFICIAL_REQUIRED_FIELDS = COMMON_REQUIRED_FIELDS | {"official", "provider", "demo_priority", "related_urls"}


def load_json_list(path: Path) -> list[dict]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path}: invalid JSON: {exc}") from exc
    if not isinstance(payload, list):
        raise ValueError(f"{path}: expected a JSON array")
    return payload


def is_http_url(value: str) -> bool:
    parsed = urlparse(value)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def validate_source(path: Path, index: int, source: object, required_fields: set[str]) -> list[str]:
    location = f"{path.relative_to(PROJECT_ROOT)}[{index}]"
    errors: list[str] = []
    if not isinstance(source, dict):
        return [f"{location}: expected object"]

    missing = sorted(required_fields - source.keys())
    if missing:
        errors.append(f"{location}: missing fields: {', '.join(missing)}")

    name = source.get("name")
    if not isinstance(name, str) or not name.strip():
        errors.append(f"{location}: name must be a non-empty string")

    url = source.get("url")
    if not isinstance(url, str) or not is_http_url(url):
        errors.append(f"{location}: url must be an absolute http(s) URL")

    topics = source.get("topics")
    if not isinstance(topics, list) or not topics or not all(isinstance(item, str) and item.strip() for item in topics):
        errors.append(f"{location}: topics must be a non-empty string list")

    priority = source.get("priority")
    if not isinstance(priority, int) or priority < 1:
        errors.append(f"{location}: priority must be a positive integer")

    use_for = source.get("use_for")
    if not isinstance(use_for, str) or not use_for.strip():
        errors.append(f"{location}: use_for must be a non-empty string")

    if path == AGENT_OFFICIAL_DOCS_PATH:
        if source.get("official") is not True:
            errors.append(f"{location}: official must be true")
        if not isinstance(source.get("provider"), str) or not source["provider"].strip():
            errors.append(f"{location}: provider must be a non-empty string")
        if not isinstance(source.get("demo_priority"), bool):
            errors.append(f"{location}: demo_priority must be boolean")
        related_urls = source.get("related_urls")
        if not isinstance(related_urls, list):
            errors.append(f"{location}: related_urls must be a list")
        elif any(not isinstance(item, str) or not is_http_url(item) for item in related_urls):
            errors.append(f"{location}: related_urls entries must be absolute http(s) URLs")

    return errors


def validate_file(path: Path, required_fields: set[str]) -> list[str]:
    errors: list[str] = []
    sources = load_json_list(path)
    seen_urls: set[str] = set()
    for index, source in enumerate(sources):
        errors.extend(validate_source(path, index, source, required_fields))
        if isinstance(source, dict) and isinstance(source.get("url"), str):
            url = source["url"]
            if url in seen_urls:
                errors.append(f"{path.relative_to(PROJECT_ROOT)}[{index}]: duplicate url: {url}")
            seen_urls.add(url)
    return errors


def main() -> int:
    errors = [
        *validate_file(CONTENT_SOURCES_PATH, COMMON_REQUIRED_FIELDS),
        *validate_file(AGENT_OFFICIAL_DOCS_PATH, OFFICIAL_REQUIRED_FIELDS),
    ]
    if errors:
        print("Strategy source validation failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    print("Strategy source validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
