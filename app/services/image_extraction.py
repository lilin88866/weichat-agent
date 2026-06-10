from html.parser import HTMLParser
import logging
from urllib.parse import urljoin, urlparse
from urllib.request import Request, build_opener, urlopen, ProxyHandler

from app.core.config import get_settings


logger = logging.getLogger(__name__)

POSITIVE_IMAGE_KEYWORDS = (
    "agent",
    "agents",
    "architecture",
    "chart",
    "code",
    "component",
    "diagram",
    "docs",
    "example",
    "flow",
    "graph",
    "guide",
    "overview",
    "pipeline",
    "quickstart",
    "rag",
    "schema",
    "screenshot",
    "tool",
    "workflow",
)

NEGATIVE_IMAGE_KEYWORDS = (
    "avatar",
    "background",
    "banner",
    "bg",
    "brand",
    "card",
    "favicon",
    "hero",
    "icon",
    "logo",
    "marketing",
    "og",
    "opengraph",
    "profile",
    "promo",
    "share",
    "social",
    "twitter",
)

DEEP_DOC_LINK_KEYWORDS = (
    "agent",
    "agents",
    "api",
    "cookbook",
    "deployment",
    "docs",
    "examples",
    "function-calling",
    "guide",
    "integrations",
    "mcp",
    "observability",
    "quickstart",
    "reference",
    "samples",
    "tools",
    "workflow",
)


def first_srcset_url(value: str) -> str:
    first_candidate = value.split(",", 1)[0].strip()
    return first_candidate.split(" ", 1)[0].strip()


class OfficialDocParser(HTMLParser):
    def __init__(self, base_url: str) -> None:
        super().__init__()
        self.base_url = base_url
        self.image_urls: list[str] = []
        self.link_urls: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag_name = tag.lower()
        attr_map = {key.lower(): value for key, value in attrs if value}

        if tag_name == "a":
            href = attr_map.get("href")
            if href:
                self.link_urls.append(urljoin(self.base_url, href))
            return

        if tag_name == "img":
            for key in ("src", "data-src", "data-original", "data-lazy-src"):
                value = attr_map.get(key)
                if value:
                    self.image_urls.append(urljoin(self.base_url, value))
                    return
            srcset = attr_map.get("srcset") or attr_map.get("data-srcset")
            if srcset:
                self.image_urls.append(urljoin(self.base_url, first_srcset_url(srcset)))
            return

        if tag_name == "source":
            srcset = attr_map.get("srcset")
            if srcset:
                self.image_urls.append(urljoin(self.base_url, first_srcset_url(srcset)))
            return

        if tag_name == "meta":
            meta_key = (attr_map.get("property") or attr_map.get("name") or "").lower()
            if meta_key in {"og:image", "og:image:url", "twitter:image", "twitter:image:src"}:
                content = attr_map.get("content")
                if content:
                    self.image_urls.append(urljoin(self.base_url, content))
            return

        if tag_name == "link":
            rel = (attr_map.get("rel") or "").lower()
            href = attr_map.get("href")
            if href and ("image_src" in rel or ("preload" in rel and attr_map.get("as") == "image")):
                self.image_urls.append(urljoin(self.base_url, href))


def is_public_http_url(url: str) -> bool:
    parsed = urlparse(url)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def same_site(url: str, candidate: str) -> bool:
    return urlparse(url).netloc == urlparse(candidate).netloc


def open_url(request: Request, timeout: int = 8):
    proxy = get_settings().content_fetch_proxy.strip()
    if not proxy:
        return urlopen(request, timeout=timeout)
    if proxy.lower() in {"none", "direct", "off", "false", "0"}:
        opener = build_opener(ProxyHandler({}))
    else:
        opener = build_opener(ProxyHandler({"http": proxy, "https": proxy}))
    return opener.open(request, timeout=timeout)


def fetch_html(url: str) -> str:
    request = Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (compatible; WeChatArticleAgent/1.0)"},
    )
    try:
        with open_url(request, timeout=8) as response:
            content_type = response.headers.get("content-type", "")
            if "text/html" not in content_type and "application/xhtml" not in content_type:
                logger.info("Skip non-html image source %s: %s", url, content_type)
                return ""
            return response.read(1_000_000).decode("utf-8", errors="ignore")
    except Exception as exc:
        logger.warning("Failed to fetch official doc page %s for images: %r", url, exc)
        return ""


def image_relevance_score(image_url: str, page_url: str = "") -> int:
    lowered = f"{image_url} {page_url}".lower()
    score = 0
    score += sum(4 for keyword in POSITIVE_IMAGE_KEYWORDS if keyword in lowered)
    score -= sum(6 for keyword in NEGATIVE_IMAGE_KEYWORDS if keyword in lowered)
    if image_url.lower().endswith((".svg", ".webp", ".png", ".jpg", ".jpeg")):
        score += 2
    if image_url.lower().endswith((".ico", ".gif")):
        score -= 5
    if any(keyword in page_url.lower() for keyword in DEEP_DOC_LINK_KEYWORDS):
        score += 4
    if urlparse(page_url).path in {"", "/"}:
        score -= 5
    return score


def link_relevance_score(source_url: str, link_url: str) -> int:
    if not is_public_http_url(link_url) or not same_site(source_url, link_url):
        return -100
    parsed = urlparse(link_url)
    if parsed.path in {"", "/"}:
        return -10
    lowered = link_url.lower()
    score = sum(3 for keyword in DEEP_DOC_LINK_KEYWORDS if keyword in lowered)
    score -= sum(5 for keyword in ("login", "pricing", "blog", "changelog", "terms", "privacy") if keyword in lowered)
    return score


def parse_doc_page(url: str) -> OfficialDocParser:
    parser = OfficialDocParser(url)
    html = fetch_html(url)
    if html:
        parser.feed(html)
    return parser


def extract_images_from_url(url: str, limit: int = 8) -> list[str]:
    if not is_public_http_url(url):
        return []

    pages_to_visit = [url]
    root_parser = parse_doc_page(url)
    ranked_links = sorted(
        set(root_parser.link_urls),
        key=lambda link: link_relevance_score(url, link),
        reverse=True,
    )
    pages_to_visit.extend(link for link in ranked_links[:6] if link_relevance_score(url, link) > 0)

    candidates: list[tuple[int, str]] = []
    seen_images = set()
    for page_url in dict.fromkeys(pages_to_visit):
        parser = root_parser if page_url == url else parse_doc_page(page_url)
        for image_url in parser.image_urls:
            if image_url in seen_images or not is_public_http_url(image_url):
                continue
            seen_images.add(image_url)
            candidates.append((image_relevance_score(image_url, page_url), image_url))

    ranked_images = sorted(candidates, key=lambda item: item[0], reverse=True)
    return [image_url for score, image_url in ranked_images if score > -4][:limit]
