import json
from pathlib import Path
from urllib.parse import urlparse


PROJECT_ROOT = Path(__file__).resolve().parents[1]
CONTENT_SOURCES_PATH = PROJECT_ROOT / "app" / "strategy" / "content_sources.json"
AGENT_OFFICIAL_DOCS_PATH = PROJECT_ROOT / "app" / "strategy" / "agent_official_docs.json"


def load_sources(path: Path) -> list[dict]:
    payload = json.loads(path.read_text(encoding="utf-8"))

    assert isinstance(payload, list)
    assert payload
    return payload


def assert_http_url(value: str) -> None:
    parsed = urlparse(value)

    assert parsed.scheme in {"http", "https"}
    assert parsed.netloc


def test_content_sources_json_can_be_parsed() -> None:
    sources = load_sources(CONTENT_SOURCES_PATH)

    for source in sources:
        assert {"name", "url", "category", "topics", "priority", "use_for"} <= source.keys()
        assert source["name"]
        assert_http_url(source["url"])
        assert isinstance(source["topics"], list)
        assert source["topics"]


def test_agent_official_docs_json_can_be_parsed() -> None:
    sources = load_sources(AGENT_OFFICIAL_DOCS_PATH)

    for source in sources:
        assert {
            "name",
            "provider",
            "url",
            "related_urls",
            "category",
            "official",
            "topics",
            "priority",
            "use_for",
            "demo_priority",
        } <= source.keys()
        assert source["official"] is True
        assert isinstance(source["demo_priority"], bool)
        assert_http_url(source["url"])
        for related_url in source["related_urls"]:
            assert_http_url(related_url)
