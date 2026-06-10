from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import HTMLResponse, RedirectResponse
from pydantic import BaseModel, Field

try:
    from langserve import add_routes
except ModuleNotFoundError:
    add_routes = None

from app.api.articles import router as articles_router
from app.chains.article_draft import article_draft_runnable
from app.core.config import get_settings
from app.db.mongodb import close_mongo_connection, connect_to_mongo

try:
    from app.services.image_extraction import extract_images_from_url
except ModuleNotFoundError:
    extract_images_from_url = None


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    await connect_to_mongo()
    yield
    await close_mongo_connection()


settings = get_settings()


class ImageExtractRequest(BaseModel):
    urls: list[str] = Field(default_factory=list, max_length=10)


app = FastAPI(title=settings.app_name, lifespan=lifespan)
app.include_router(articles_router)
if add_routes is not None:
    add_routes(app, article_draft_runnable, path="/langserve/article-draft")


@app.get("/", tags=["root"])
async def root() -> dict[str, object]:
    routes = {
        "agent_ui": "/agent/input",
        "agent_result": "/agent/result",
        "agent_history": "/agent/history",
        "docs": "/docs",
        "health": "/health",
        "article_draft": "/agent/articles/draft",
        "article_drafts": "/agent/articles/drafts",
        "extract_images": "/agent/images/extract",
    }
    if add_routes is not None:
        routes["langserve_article_draft"] = "/langserve/article-draft"

    return {
        "name": settings.app_name,
        "status": "running",
        "routes": routes,
    }


@app.get("/agent", tags=["agent-ui"])
async def agent_redirect() -> RedirectResponse:
    return RedirectResponse(url="/agent/input")


@app.post("/agent/images/extract", tags=["agent-ui"])
async def extract_images(payload: ImageExtractRequest) -> dict[str, list[str]]:
    if extract_images_from_url is None:
        return {"image_urls": []}
    image_urls: list[str] = []
    seen = set()
    for url in payload.urls:
        for image_url in extract_images_from_url(url):
            if image_url in seen:
                continue
            seen.add(image_url)
            image_urls.append(image_url)
            if len(image_urls) >= 24:
                return {"image_urls": image_urls}
    return {"image_urls": image_urls}


@app.get("/agent/input", response_class=HTMLResponse, tags=["agent-ui"])
async def agent_input_ui() -> str:
    return """
<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>微信公众号 AI 文章 Agent</title>
  <style>
    :root {
      color-scheme: light;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      background: #ffffff;
      color: #171717;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      min-height: 100vh;
      background:
        radial-gradient(circle at top left, rgba(37, 99, 235, 0.10), transparent 32rem),
        linear-gradient(180deg, #ffffff 0%, #f7f7f8 100%);
    }
    main.chat-shell {
      min-height: 100vh;
      display: grid;
      grid-template-rows: auto 1fr auto;
    }
    .topbar {
      position: sticky;
      top: 0;
      z-index: 10;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 16px;
      padding: 16px 22px;
      background: rgba(255, 255, 255, 0.86);
      border-bottom: 1px solid #ececf1;
      backdrop-filter: blur(18px);
    }
    .brand {
      display: flex;
      align-items: center;
      gap: 10px;
      font-weight: 750;
    }
    .brand-badge {
      display: grid;
      place-items: center;
      width: 34px;
      height: 34px;
      border-radius: 12px;
      background: #111827;
      color: #fff;
      font-size: 14px;
      font-weight: 800;
    }
    .topbar a {
      border-radius: 999px;
      padding: 9px 13px;
      background: #f4f4f5;
      color: #27272a;
      font-size: 14px;
      font-weight: 650;
      text-decoration: none;
      display: inline-block;
    }
    .chat-body {
      width: min(900px, calc(100vw - 32px));
      margin: 0 auto;
      padding: 46px 0 180px;
    }
    .hero {
      text-align: center;
      margin: 36px auto 28px;
    }
    .hero h1 {
      margin: 0;
      font-size: clamp(30px, 5vw, 48px);
      letter-spacing: -0.04em;
    }
    .hero p {
      margin: 12px auto 0;
      max-width: 640px;
      color: #6b7280;
      line-height: 1.7;
    }
    .message-list {
      display: grid;
      gap: 18px;
    }
    .thinking-panel {
      display: none;
      border: 1px solid #e5e7eb;
      border-radius: 20px;
      background: rgba(255, 255, 255, 0.92);
      box-shadow: 0 14px 32px rgba(15, 23, 42, 0.06);
      padding: 16px 18px;
      margin-bottom: 18px;
    }
    .thinking-panel h2 {
      margin: 0 0 10px;
      font-size: 17px;
    }
    .thinking-note {
      margin: 0 0 12px;
      color: #6b7280;
      font-size: 13px;
      line-height: 1.6;
    }
    .thinking-steps {
      display: grid;
      gap: 8px;
      margin: 0;
      padding: 0;
      list-style: none;
    }
    .thinking-step {
      display: grid;
      grid-template-columns: 20px 1fr;
      gap: 10px;
      align-items: start;
      color: #6b7280;
      font-size: 14px;
      line-height: 1.5;
    }
    .step-dot {
      display: grid;
      place-items: center;
      width: 20px;
      height: 20px;
      border-radius: 999px;
      background: #e5e7eb;
      color: #6b7280;
      font-size: 12px;
      font-weight: 800;
    }
    .thinking-step.active { color: #1f2937; font-weight: 650; }
    .thinking-step.active .step-dot { background: #dbeafe; color: #2563eb; }
    .thinking-step.done { color: #374151; }
    .thinking-step.done .step-dot { background: #dcfce7; color: #15803d; }
    .message {
      display: grid;
      grid-template-columns: 36px minmax(0, 1fr);
      gap: 12px;
      align-items: start;
    }
    .avatar {
      display: grid;
      place-items: center;
      width: 36px;
      height: 36px;
      border-radius: 999px;
      background: #111827;
      color: #fff;
      font-size: 13px;
      font-weight: 800;
    }
    .avatar.user { background: #2563eb; }
    .bubble {
      max-width: 100%;
      border: 1px solid #ececf1;
      border-radius: 20px;
      padding: 16px 18px;
      background: rgba(255, 255, 255, 0.92);
      box-shadow: 0 14px 32px rgba(15, 23, 42, 0.06);
    }
    .bubble p {
      margin: 0;
      color: #52525b;
      line-height: 1.7;
    }
    .bubble strong { color: #18181b; }
    .composer-wrap {
      position: fixed;
      left: 0;
      right: 0;
      bottom: 0;
      z-index: 20;
      padding: 18px 16px 22px;
      background: linear-gradient(180deg, rgba(247, 247, 248, 0), #f7f7f8 28%);
    }
    .composer {
      width: min(900px, calc(100vw - 32px));
      margin: 0 auto;
      border: 1px solid #d9d9e3;
      border-radius: 28px;
      background: #fff;
      box-shadow: 0 20px 48px rgba(15, 23, 42, 0.14);
      padding: 14px;
    }
    label {
      display: block;
      margin: 14px 0 8px;
      font-size: 13px;
      color: #52525b;
      font-weight: 650;
    }
    textarea {
      width: 100%;
      border: 1px solid #e4e4e7;
      border-radius: 16px;
      padding: 12px 14px;
      font: inherit;
      outline: none;
      resize: vertical;
      background: #fafafa;
    }
    textarea:focus {
      border-color: #a1a1aa;
      box-shadow: 0 0 0 3px rgba(24, 24, 27, 0.08);
    }
    .prompt-input {
      min-height: 72px;
      max-height: 220px;
      border: 0;
      background: transparent;
      padding: 4px 6px 10px;
      font-size: 16px;
      line-height: 1.6;
    }
    .prompt-input:focus { box-shadow: none; }
    .composer-actions {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      padding-top: 8px;
    }
    .left-actions, .right-actions {
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
      align-items: center;
    }
    button {
      border: 0;
      border-radius: 999px;
      padding: 10px 14px;
      background: #111827;
      color: white;
      font: inherit;
      font-weight: 700;
      cursor: pointer;
    }
    button:disabled {
      opacity: 0.65;
      cursor: not-allowed;
    }
    .secondary-button {
      background: #f4f4f5;
      color: #27272a;
    }
    details.advanced {
      margin-top: 8px;
      border-top: 1px solid #f1f1f3;
      padding-top: 8px;
    }
    details.advanced summary {
      cursor: pointer;
      color: #52525b;
      font-size: 14px;
      font-weight: 650;
      user-select: none;
    }
    .advanced-grid {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 12px;
      margin-top: 10px;
    }
    .advanced-grid textarea { min-height: 90px; }
    .result {
      white-space: pre-wrap;
      word-break: break-word;
      background: #0f172a;
      color: #e5e7eb;
      border-radius: 16px;
      max-height: 520px;
      padding: 18px;
      overflow: auto;
      margin: 14px 0 0;
    }
    .wechat-preview {
      border: 1px solid #e5e7eb;
      border-radius: 16px;
      background: #fff;
      padding: 20px;
      margin-top: 14px;
      line-height: 1.75;
      color: #111827;
    }
    .wechat-preview h2 { margin: 22px 0 10px; font-size: 22px; }
    .wechat-preview h3 { margin: 18px 0 8px; font-size: 18px; }
    .wechat-preview p { color: #1f2937; margin: 10px 0; }
    .wechat-preview figure { margin: 18px 0; }
    .wechat-preview img { max-width: 100%; border-radius: 12px; }
    .wechat-preview figcaption { color: #64748b; font-size: 13px; margin-top: 8px; }
    .wechat-preview pre {
      white-space: pre-wrap;
      word-break: break-word;
      background: #0f172a;
      color: #e5e7eb;
      border-radius: 12px;
      padding: 14px;
      overflow: auto;
    }
    .result-section {
      display: none;
    }
    .image-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
      gap: 14px;
      margin: 16px 0 20px;
    }
    .image-card {
      border: 1px solid #e5e7eb;
      border-radius: 14px;
      overflow: hidden;
      background: #f8fafc;
    }
    .image-card img {
      width: 100%;
      height: 140px;
      object-fit: cover;
      display: block;
    }
    .image-card a {
      display: block;
      border-radius: 0;
      background: transparent;
      color: #2563eb;
      padding: 10px;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
      font-size: 13px;
    }
    .error {
      color: #b91c1c;
      background: #fee2e2;
      border-radius: 12px;
      padding: 12px;
      display: none;
      margin-top: 12px;
    }
    @media (max-width: 860px) {
      .topbar { padding: 12px 14px; }
      .chat-body { width: calc(100vw - 24px); padding-top: 22px; }
      .advanced-grid { grid-template-columns: 1fr; }
      .composer { width: calc(100vw - 24px); border-radius: 22px; }
      .hero { margin-top: 14px; }
    }
  </style>
</head>
<body>
  <main class="chat-shell">
    <header class="topbar">
      <div class="brand">
        <span class="brand-badge">AI</span>
        <span>微信公众号文章 Agent</span>
      </div>
      <a href="/agent/history">历史记录</a>
    </header>

    <section class="chat-body">
      <div class="hero">
        <h1>今天写什么？</h1>
        <p>像和 GPT 对话一样输入你的选题。来源链接、图片 URL 和额外要求可以放在下方高级设置里。</p>
      </div>

      <div id="message-list" class="message-list">
        <article class="message">
          <div class="avatar">AI</div>
          <div class="bubble">
            <p><strong>我可以帮你生成微信订阅号草稿。</strong></p>
            <p>输入一个问题或选题，例如“Agent 是怎么工作的？用小林面试风格讲清楚，并加一个最小 Python demo”。</p>
          </div>
        </article>

        <section id="thinking-panel" class="thinking-panel">
          <h2>生成过程</h2>
          <p class="thinking-note">这里展示的是生成过程摘要，方便你知道 Agent 正在做什么；不展示模型内部隐藏推理。</p>
          <ol id="thinking-steps" class="thinking-steps"></ol>
        </section>

        <article id="result-section" class="message result-section">
          <div class="avatar">AI</div>
          <div class="bubble">
            <div class="composer-actions">
              <div class="left-actions">
                <button id="copy-button" class="secondary-button" type="button">复制微信富文本</button>
                <button id="clear-button" class="secondary-button" type="button">清除结果</button>
              </div>
            </div>
            <section id="images-section" style="display:none;">
              <h2>文章配图</h2>
              <div id="image-grid" class="image-grid"></div>
            </section>
            <h2>微信富文本预览</h2>
            <div id="wechat-preview" class="wechat-preview"></div>
            <h2>完整结构化结果</h2>
            <pre id="result" class="result"></pre>
          </div>
        </article>
      </div>
    </section>

    <section class="composer-wrap">
      <form id="agent-form" class="composer">
        <textarea id="topic" class="prompt-input" name="topic" placeholder="给微信公众号写一篇：Agent 是怎么工作的？用小林面试风格，加入最小代码 demo..." required></textarea>

        <details class="advanced">
          <summary>高级设置：素材、来源、图片和额外要求</summary>
          <div class="advanced-grid">
            <div>
              <label for="source">素材、链接摘要或背景信息</label>
              <textarea id="source" name="source" placeholder="可以粘贴官网摘要、文章片段、你的背景说明等。"></textarea>
            </div>
            <div>
              <label for="notes">额外要求</label>
              <textarea id="notes" name="notes" placeholder="例如：输出微信 HTML 富文本；配图放在相关段落；代码 demo 不要真实 API Key。"></textarea>
            </div>
            <div>
              <label for="source-urls">来源 URL（一行一个）</label>
              <textarea id="source-urls" name="source-urls" placeholder="例如：https://docs.langchain.com/"></textarea>
            </div>
            <div>
              <label for="image-urls">图片 URL（一行一个）</label>
              <textarea id="image-urls" name="image-urls" placeholder="可以粘贴官网图片、架构图、流程图链接。"></textarea>
            </div>
          </div>
        </details>

        <div id="error" class="error"></div>
        <div class="composer-actions">
          <div class="left-actions">
            <button id="extract-images-button" class="secondary-button" type="button">从来源获取图片</button>
          </div>
          <div class="right-actions">
            <button id="submit-button" type="submit">发送</button>
          </div>
        </div>
      </form>
    </section>
  </main>
  <script>
    const form = document.getElementById("agent-form");
    const errorBox = document.getElementById("error");
    const button = document.getElementById("submit-button");
    const resultSection = document.getElementById("result-section");
    const result = document.getElementById("result");
    const imagesSection = document.getElementById("images-section");
    const imageGrid = document.getElementById("image-grid");
    const copyButton = document.getElementById("copy-button");
    const clearButton = document.getElementById("clear-button");
    const extractImagesButton = document.getElementById("extract-images-button");
    const messageList = document.getElementById("message-list");
    const wechatPreview = document.getElementById("wechat-preview");
    const thinkingPanel = document.getElementById("thinking-panel");
    const thinkingSteps = document.getElementById("thinking-steps");
    let statusMessage = null;
    let latestDraft = null;
    let currentThinkingSteps = [];

    function formatDraft(data) {
      return [
        `ID: ${data.id || "未保存"}`,
        `公众号: ${data.account_name}`,
        `选题: ${data.topic}`,
        "",
        "搜索到的图片:",
        ...(data.image_urls || []).map((item) => `- ${item}`),
        "",
        "标题候选:",
        ...(data.title_options || []).map((item) => `- ${item}`),
        "",
        "摘要:",
        data.summary || "",
        "",
        "正文文本:",
        data.markdown || "",
        "",
        "封面图提示词:",
        data.cover_image_prompt || "",
        "",
        "配图改编提示词:",
        ...(data.image_rewrite_prompts || []).map((item) => `- ${item}`),
        "",
        "标签:",
        ...(data.tags || []).map((item) => `- ${item}`),
        "",
        "来源链接:",
        ...(data.source_urls || []).map((item) => `- ${item}`),
        "",
        "风险提示:",
        ...(data.risk_notes || []).map((item) => `- ${item}`),
        "",
        "历史相似草稿:",
        ...(data.similar_drafts || []).map((item) => `- ${item}`),
      ].join("\\n");
    }

    function renderImages(imageUrls) {
      imageGrid.innerHTML = "";
      if (!imageUrls || imageUrls.length === 0) {
        imagesSection.style.display = "none";
        return;
      }
      for (const url of imageUrls) {
        const card = document.createElement("div");
        card.className = "image-card";

        const image = document.createElement("img");
        image.src = url;
        image.alt = "搜索到的图片";
        image.loading = "lazy";
        image.onerror = () => {
          image.style.display = "none";
        };

        const link = document.createElement("a");
        link.href = url;
        link.target = "_blank";
        link.rel = "noopener noreferrer";
        link.textContent = url;

        card.appendChild(image);
        card.appendChild(link);
        imageGrid.appendChild(card);
      }
      imagesSection.style.display = "block";
    }

    function escapeHtml(value) {
      return String(value)
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#039;");
    }

    function createGeneratedCoverDataUrl(data) {
      const title = (data.title_options?.[0] || data.topic || "AI 科普文章").slice(0, 32);
      const prompt = (data.cover_image_prompt || "AI Agent 科普封面图").slice(0, 88);
      const svg = `
        <svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630">
          <defs>
            <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
              <stop offset="0%" stop-color="#eff6ff"/>
              <stop offset="55%" stop-color="#dbeafe"/>
              <stop offset="100%" stop-color="#f8fafc"/>
            </linearGradient>
            <filter id="shadow" x="-20%" y="-20%" width="140%" height="140%">
              <feDropShadow dx="0" dy="18" stdDeviation="22" flood-color="#1e3a8a" flood-opacity="0.18"/>
            </filter>
          </defs>
          <rect width="1200" height="630" fill="url(#bg)"/>
          <circle cx="980" cy="120" r="170" fill="#bfdbfe" opacity="0.55"/>
          <circle cx="160" cy="500" r="150" fill="#93c5fd" opacity="0.35"/>
          <g filter="url(#shadow)">
            <rect x="100" y="96" width="1000" height="438" rx="42" fill="#ffffff" opacity="0.92"/>
          </g>
          <text x="150" y="190" font-family="Arial, sans-serif" font-size="34" fill="#2563eb" font-weight="700">微信公众号 AI 文章 Agent</text>
          <text x="150" y="286" font-family="Arial, 'Microsoft YaHei', sans-serif" font-size="54" fill="#0f172a" font-weight="800">${escapeHtml(title)}</text>
          <foreignObject x="150" y="330" width="820" height="120">
            <div xmlns="http://www.w3.org/1999/xhtml" style="font: 28px Arial, sans-serif; color:#475569; line-height:1.45;">${escapeHtml(prompt)}</div>
          </foreignObject>
          <g transform="translate(850 300)">
            <rect x="0" y="0" width="150" height="110" rx="28" fill="#2563eb"/>
            <circle cx="44" cy="42" r="12" fill="#dbeafe"/>
            <circle cx="106" cy="42" r="12" fill="#dbeafe"/>
            <path d="M42 74 C68 96, 96 96, 118 74" stroke="#dbeafe" stroke-width="9" fill="none" stroke-linecap="round"/>
            <path d="M75 -42 L75 0" stroke="#2563eb" stroke-width="12" stroke-linecap="round"/>
            <circle cx="75" cy="-54" r="18" fill="#2563eb"/>
          </g>
        </svg>
      `;
      return `data:image/svg+xml;charset=utf-8,${encodeURIComponent(svg)}`;
    }

    async function fetchExtractedImageUrls(sourceUrls) {
      const response = await fetch("/agent/images/extract", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ urls: sourceUrls }),
      });
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      return data.image_urls || [];
    }

    function renderResult(data) {
      latestDraft = data;
      const images = [createGeneratedCoverDataUrl(data), ...(data.image_urls || [])];
      renderImages(images);
      wechatPreview.innerHTML = data.markdown || "<p>暂无正文。</p>";
      result.textContent = formatDraft(data);
      updateThinkingStep("render", "done");
      updateThinkingStep("finish", "done");
      resultSection.style.display = "grid";
      statusMessage?.remove();
      statusMessage = null;
      resultSection.scrollIntoView({ behavior: "smooth", block: "center" });
    }

    function appendMessage(role, text) {
      const article = document.createElement("article");
      article.className = "message";

      const avatar = document.createElement("div");
      avatar.className = role === "user" ? "avatar user" : "avatar";
      avatar.textContent = role === "user" ? "你" : "AI";

      const bubble = document.createElement("div");
      bubble.className = "bubble";
      const paragraph = document.createElement("p");
      paragraph.textContent = text;
      bubble.appendChild(paragraph);

      article.appendChild(avatar);
      article.appendChild(bubble);
      messageList.insertBefore(article, resultSection);
      article.scrollIntoView({ behavior: "smooth", block: "center" });
      return article;
    }

    function showStatus(text) {
      statusMessage?.remove();
      statusMessage = appendMessage("assistant", text);
    }

    function resetThinkingSteps() {
      currentThinkingSteps = [
        { id: "input", label: "解析你的选题、素材、来源 URL 和额外要求。", status: "active" },
        { id: "sources", label: "匹配策略文件中的官方文档和主流来源。", status: "pending" },
        { id: "images", label: "从来源 URL 尝试提取官方深层文档配图。", status: "pending" },
        { id: "generate", label: "调用后端 Agent 生成微信订阅号 HTML 草稿。", status: "pending" },
        { id: "render", label: "渲染微信富文本预览，并准备一键复制。", status: "pending" },
        { id: "finish", label: "生成完成，等待人工检查事实、来源和版权。", status: "pending" },
      ];
      renderThinkingSteps();
      thinkingPanel.style.display = "block";
      thinkingPanel.scrollIntoView({ behavior: "smooth", block: "center" });
    }

    function renderThinkingSteps() {
      thinkingSteps.innerHTML = "";
      for (const step of currentThinkingSteps) {
        const item = document.createElement("li");
        item.className = `thinking-step ${step.status || "pending"}`;

        const dot = document.createElement("span");
        dot.className = "step-dot";
        dot.textContent = step.status === "done" ? "✓" : step.status === "active" ? "…" : "·";

        const text = document.createElement("span");
        text.textContent = step.label;

        item.appendChild(dot);
        item.appendChild(text);
        thinkingSteps.appendChild(item);
      }
    }

    function updateThinkingStep(id, status, label) {
      currentThinkingSteps = currentThinkingSteps.map((step) => {
        if (step.id !== id) return step;
        return { ...step, status, label: label || step.label };
      });
      renderThinkingSteps();
    }

    function activateThinkingStep(id) {
      let passedTarget = false;
      currentThinkingSteps = currentThinkingSteps.map((step) => {
        if (step.id === id) {
          passedTarget = true;
          return { ...step, status: "active" };
        }
        if (!passedTarget && step.status !== "done") {
          return { ...step, status: "done" };
        }
        return step;
      });
      renderThinkingSteps();
    }

    function htmlToPlainText(html) {
      const node = document.createElement("div");
      node.innerHTML = html || "";
      return node.innerText || node.textContent || "";
    }

    async function copyWechatRichHtml(html, fallbackText) {
      const plainText = htmlToPlainText(html) || fallbackText || "";
      if (navigator.clipboard?.write && window.ClipboardItem) {
        await navigator.clipboard.write([
          new ClipboardItem({
            "text/html": new Blob([html || plainText], { type: "text/html" }),
            "text/plain": new Blob([plainText], { type: "text/plain" }),
          }),
        ]);
        return;
      }
      await navigator.clipboard.writeText(plainText);
    }

    extractImagesButton.addEventListener("click", async () => {
      const sourceUrls = document.getElementById("source-urls").value
        .split("\\n")
        .map((item) => item.trim())
        .filter(Boolean);
      if (!sourceUrls.length) {
        errorBox.textContent = "请先填写来源 URL。";
        errorBox.style.display = "block";
        return;
      }

      extractImagesButton.disabled = true;
      extractImagesButton.textContent = "正在获取图片...";
      try {
        const imageUrls = await fetchExtractedImageUrls(sourceUrls);
        document.getElementById("image-urls").value = imageUrls.join("\\n");
        errorBox.style.display = "none";
      } catch (error) {
        errorBox.textContent = `获取图片失败：${error.message}`;
        errorBox.style.display = "block";
      } finally {
        extractImagesButton.disabled = false;
        extractImagesButton.textContent = "从来源 URL 获取图片";
      }
    });

    function loadLatestResult() {
      const raw = localStorage.getItem("wechat_agent_latest_result");
      if (!raw) return;
      try {
        renderResult(JSON.parse(raw));
      } catch (_) {
        localStorage.removeItem("wechat_agent_latest_result");
      }
    }

    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      errorBox.style.display = "none";
      button.textContent = "正在生成，请稍候...";
      button.disabled = true;

      const topic = document.getElementById("topic").value.trim();
      const source = document.getElementById("source").value.trim();
      const sourceUrls = document.getElementById("source-urls").value
        .split("\\n")
        .map((item) => item.trim())
        .filter(Boolean);
      let imageUrls = document.getElementById("image-urls").value
        .split("\\n")
        .map((item) => item.trim())
        .filter(Boolean);
      const notes = document.getElementById("notes").value.trim();

      try {
        resetThinkingSteps();
        appendMessage("user", topic);
        updateThinkingStep("input", "done");
        activateThinkingStep("sources");
        showStatus("正在整理来源、图片和写作要求，准备调用后端 Agent 生成草稿...");

        if (!imageUrls.length && sourceUrls.length) {
          try {
            updateThinkingStep("sources", "done");
            activateThinkingStep("images");
            showStatus("正在从来源 URL 尝试提取官网图片...");
            imageUrls = await fetchExtractedImageUrls(sourceUrls);
            document.getElementById("image-urls").value = imageUrls.join("\\n");
            updateThinkingStep(
              "images",
              "done",
              imageUrls.length
                ? `已提取 ${imageUrls.length} 张候选图片，优先保留官方深层文档配图。`
                : "未提取到可用官方配图，将按规则生成配图建议。"
            );
          } catch (_) {
            imageUrls = [];
            updateThinkingStep("images", "done", "图片提取失败或无可用图片，将按规则生成配图建议。");
          }
        } else {
          updateThinkingStep("sources", "done");
          updateThinkingStep(
            "images",
            "done",
            imageUrls.length ? `使用你提供的 ${imageUrls.length} 张图片 URL。` : "没有图片 URL，将按规则生成配图建议。"
          );
        }

        activateThinkingStep("generate");
        showStatus("开始生成微信订阅号草稿，模型生成期间请稍候...");

        const imageSourceText = imageUrls.length
          ? `${source}\\n\\n搜索到的图片：\\n${imageUrls.map((url) => `- ${url}`).join("\\n")}`.trim()
          : source;

        const sources = sourceUrls.length
          ? sourceUrls.map((url, index) => ({
              title: `${topic.slice(0, 180)} - 来源 ${index + 1}`,
              url,
              summary: imageSourceText.slice(0, 1000) || `来源链接：${url}`,
              content: imageSourceText || `来源链接：${url}`,
              source: "用户输入",
              discovery_method: "用户在来源 URL 输入框手动提供",
            }))
          : imageSourceText
            ? [{
              title: topic.slice(0, 200),
              summary: imageSourceText.slice(0, 1000),
              content: imageSourceText,
              source: "用户输入",
              discovery_method: "用户在素材输入框手动提供",
            }]
            : [];

        const response = await fetch("/agent/articles/draft", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            topic,
            sources,
            image_urls: imageUrls,
            manual_notes: notes || "请写成通俗、科普、教学型的公众号草稿。",
            save_to_db: true,
          }),
        });

        if (!response.ok) {
          const errorPayload = await response.json().catch(() => ({}));
          const detail = Array.isArray(errorPayload.detail)
            ? errorPayload.detail.map((item) => `${item.loc?.join(".") || "field"}: ${item.msg}`).join("\\n")
            : errorPayload.detail;
          throw new Error(detail || `HTTP ${response.status}`);
        }

        const data = await response.json();
        localStorage.setItem("wechat_agent_latest_result", JSON.stringify(data));
        updateThinkingStep("generate", "done", "后端 Agent 已返回草稿，开始渲染富文本。");
        activateThinkingStep("render");
        renderResult(data);
      } catch (error) {
        statusMessage?.remove();
        statusMessage = null;
        updateThinkingStep("finish", "active", `生成中断：${error.message}`);
        errorBox.textContent = error.message;
        errorBox.style.display = "block";
      } finally {
        button.disabled = false;
        button.textContent = "发送";
      }
    });

    copyButton.addEventListener("click", async () => {
      await copyWechatRichHtml(latestDraft?.markdown || wechatPreview.innerHTML, result.textContent || "");
      copyButton.textContent = "已复制";
      setTimeout(() => copyButton.textContent = "复制微信富文本", 1200);
    });

    clearButton.addEventListener("click", () => {
      localStorage.removeItem("wechat_agent_latest_result");
      imageGrid.innerHTML = "";
      imagesSection.style.display = "none";
      latestDraft = null;
      wechatPreview.innerHTML = "";
      result.textContent = "";
      resultSection.style.display = "none";
      thinkingPanel.style.display = "none";
      thinkingSteps.innerHTML = "";
      currentThinkingSteps = [];
      statusMessage?.remove();
      statusMessage = null;
    });

    loadLatestResult();
  </script>
</body>
</html>
"""


@app.get("/agent/result", response_class=HTMLResponse, tags=["agent-ui"])
async def agent_result_ui() -> str:
    return """
<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Agent 生成结果</title>
  <style>
    :root {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      background: #f6f7fb;
      color: #1f2937;
    }
    body { margin: 0; padding: 32px; }
    main { max-width: 1080px; margin: 0 auto; }
    .card {
      background: #fff;
      border: 1px solid #e5e7eb;
      border-radius: 18px;
      box-shadow: 0 16px 40px rgba(15, 23, 42, 0.08);
      padding: 24px;
    }
    .actions { display: flex; gap: 12px; flex-wrap: wrap; margin: 16px 0 20px; }
    a, button {
      border: 0;
      border-radius: 12px;
      padding: 10px 14px;
      background: #2563eb;
      color: white;
      font-weight: 700;
      cursor: pointer;
      text-decoration: none;
      font: inherit;
    }
    button.secondary, a.secondary { background: #64748b; }
    pre {
      white-space: pre-wrap;
      word-break: break-word;
      background: #0f172a;
      color: #e5e7eb;
      border-radius: 14px;
      min-height: 420px;
      padding: 18px;
      overflow: auto;
    }
    .wechat-preview {
      border: 1px solid #e5e7eb;
      border-radius: 16px;
      background: #fff;
      padding: 20px;
      margin: 16px 0 20px;
      line-height: 1.75;
      color: #111827;
    }
    .wechat-preview h2 { margin: 22px 0 10px; font-size: 22px; }
    .wechat-preview h3 { margin: 18px 0 8px; font-size: 18px; }
    .wechat-preview p { color: #1f2937; margin: 10px 0; }
    .wechat-preview figure { margin: 18px 0; }
    .wechat-preview img { max-width: 100%; border-radius: 12px; }
    .wechat-preview figcaption { color: #64748b; font-size: 13px; margin-top: 8px; }
    .wechat-preview pre {
      white-space: pre-wrap;
      word-break: break-word;
      background: #0f172a;
      color: #e5e7eb;
      border-radius: 12px;
      padding: 14px;
      overflow: auto;
    }
    .image-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
      gap: 14px;
      margin: 16px 0 20px;
    }
    .image-card {
      border: 1px solid #e5e7eb;
      border-radius: 14px;
      overflow: hidden;
      background: #f8fafc;
    }
    .image-card img {
      width: 100%;
      height: 140px;
      object-fit: cover;
      display: block;
    }
    .image-card a {
      display: block;
      border-radius: 0;
      background: transparent;
      color: #2563eb;
      padding: 10px;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
      font-size: 13px;
    }
    .empty {
      padding: 16px;
      border-radius: 12px;
      background: #fff7ed;
      color: #9a3412;
    }
  </style>
</head>
<body>
  <main>
    <div class="card">
      <h1>Agent 生成结果</h1>
      <p>这里展示最近一次输入内容生成的公众号草稿。</p>
      <div class="actions">
        <a href="/agent/input">返回输入页面</a>
        <a href="/agent/history" class="secondary">查看历史记录</a>
        <button id="copy-button" class="secondary" type="button">复制微信富文本</button>
        <button id="clear-button" class="secondary" type="button">清除结果</button>
      </div>
      <div id="empty" class="empty" style="display:none;">暂无生成结果，请先返回输入页面生成。</div>
      <section id="images-section" style="display:none;">
        <h2>搜索到的图片</h2>
        <div id="image-grid" class="image-grid"></div>
      </section>
      <h2>微信富文本预览</h2>
      <div id="wechat-preview" class="wechat-preview"></div>
      <h2>完整结构化结果</h2>
      <pre id="result"></pre>
    </div>
  </main>
  <script>
    const storageKey = "wechat_agent_latest_result";
    const result = document.getElementById("result");
    const empty = document.getElementById("empty");
    const imagesSection = document.getElementById("images-section");
    const imageGrid = document.getElementById("image-grid");
    const copyButton = document.getElementById("copy-button");
    const clearButton = document.getElementById("clear-button");
    const wechatPreview = document.getElementById("wechat-preview");
    let latestDraft = null;

    function formatDraft(data) {
      return [
        `ID: ${data.id || "未保存"}`,
        `公众号: ${data.account_name}`,
        `选题: ${data.topic}`,
        "",
        "搜索到的图片:",
        ...(data.image_urls || []).map((item) => `- ${item}`),
        "",
        "标题候选:",
        ...(data.title_options || []).map((item) => `- ${item}`),
        "",
        "摘要:",
        data.summary || "",
        "",
        "正文文本:",
        data.markdown || "",
        "",
        "封面图提示词:",
        data.cover_image_prompt || "",
        "",
        "配图改编提示词:",
        ...(data.image_rewrite_prompts || []).map((item) => `- ${item}`),
        "",
        "标签:",
        ...(data.tags || []).map((item) => `- ${item}`),
        "",
        "来源链接:",
        ...(data.source_urls || []).map((item) => `- ${item}`),
        "",
        "风险提示:",
        ...(data.risk_notes || []).map((item) => `- ${item}`),
        "",
        "历史相似草稿:",
        ...(data.similar_drafts || []).map((item) => `- ${item}`),
      ].join("\\n");
    }

    function renderImages(imageUrls) {
      imageGrid.innerHTML = "";
      if (!imageUrls || imageUrls.length === 0) {
        imagesSection.style.display = "none";
        return;
      }
      for (const url of imageUrls) {
        const card = document.createElement("div");
        card.className = "image-card";

        const image = document.createElement("img");
        image.src = url;
        image.alt = "搜索到的图片";
        image.loading = "lazy";
        image.onerror = () => {
          image.style.display = "none";
        };

        const link = document.createElement("a");
        link.href = url;
        link.target = "_blank";
        link.rel = "noopener noreferrer";
        link.textContent = url;

        card.appendChild(image);
        card.appendChild(link);
        imageGrid.appendChild(card);
      }
      imagesSection.style.display = "block";
    }

    function loadResult() {
      const raw = localStorage.getItem(storageKey);
      if (!raw) {
        empty.style.display = "block";
        wechatPreview.style.display = "none";
        result.style.display = "none";
        return;
      }
      const data = JSON.parse(raw);
      latestDraft = data;
      empty.style.display = "none";
      wechatPreview.style.display = "block";
      result.style.display = "block";
      renderImages(data.image_urls || []);
      wechatPreview.innerHTML = data.markdown || "<p>暂无正文。</p>";
      result.textContent = formatDraft(data);
    }

    function htmlToPlainText(html) {
      const node = document.createElement("div");
      node.innerHTML = html || "";
      return node.innerText || node.textContent || "";
    }

    async function copyWechatRichHtml(html, fallbackText) {
      const plainText = htmlToPlainText(html) || fallbackText || "";
      if (navigator.clipboard?.write && window.ClipboardItem) {
        await navigator.clipboard.write([
          new ClipboardItem({
            "text/html": new Blob([html || plainText], { type: "text/html" }),
            "text/plain": new Blob([plainText], { type: "text/plain" }),
          }),
        ]);
        return;
      }
      await navigator.clipboard.writeText(plainText);
    }

    copyButton.addEventListener("click", async () => {
      await copyWechatRichHtml(latestDraft?.markdown || wechatPreview.innerHTML, result.textContent || "");
      copyButton.textContent = "已复制";
      setTimeout(() => copyButton.textContent = "复制微信富文本", 1200);
    });

    clearButton.addEventListener("click", () => {
      localStorage.removeItem(storageKey);
      imageGrid.innerHTML = "";
      imagesSection.style.display = "none";
      wechatPreview.innerHTML = "";
      latestDraft = null;
      loadResult();
    });

    loadResult();
  </script>
</body>
</html>
"""


@app.get("/agent/history", response_class=HTMLResponse, tags=["agent-ui"])
async def agent_history_ui() -> str:
    return """
<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Agent 历史记录</title>
  <style>
    :root {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      background: #f6f7fb;
      color: #1f2937;
    }
    body { margin: 0; padding: 32px; }
    main { max-width: 1080px; margin: 0 auto; }
    .card {
      background: #fff;
      border: 1px solid #e5e7eb;
      border-radius: 18px;
      box-shadow: 0 16px 40px rgba(15, 23, 42, 0.08);
      padding: 24px;
    }
    .actions { display: flex; gap: 12px; flex-wrap: wrap; margin: 16px 0 20px; }
    a, button {
      border: 0;
      border-radius: 12px;
      padding: 10px 14px;
      background: #2563eb;
      color: white;
      font-weight: 700;
      cursor: pointer;
      text-decoration: none;
      font: inherit;
    }
    a.secondary, button.secondary { background: #64748b; }
    button.danger { background: #dc2626; }
    .history-list { display: grid; gap: 14px; }
    .history-item {
      border: 1px solid #e5e7eb;
      border-radius: 14px;
      padding: 16px;
      background: #f8fafc;
    }
    .history-item h2 { margin: 0 0 8px; font-size: 18px; }
    .meta { color: #64748b; font-size: 13px; margin-bottom: 10px; }
    .summary { color: #475569; white-space: pre-wrap; }
    .empty {
      padding: 16px;
      border-radius: 12px;
      background: #fff7ed;
      color: #9a3412;
    }
  </style>
</head>
<body>
  <main>
    <div class="card">
      <h1>Agent 历史记录</h1>
      <p>这里展示已保存到 MongoDB 的文章草稿历史。</p>
      <div class="actions">
        <a href="/agent/input">返回输入页面</a>
        <button id="refresh-button" class="secondary" type="button">刷新历史</button>
        <button id="clear-history-button" class="danger" type="button">清空历史</button>
      </div>
      <div id="empty" class="empty" style="display:none;">暂无历史记录。</div>
      <div id="history-list" class="history-list"></div>
    </div>
  </main>
  <script>
    const list = document.getElementById("history-list");
    const empty = document.getElementById("empty");
    const refreshButton = document.getElementById("refresh-button");
    const clearHistoryButton = document.getElementById("clear-history-button");

    function getTitle(item) {
      return item.title_options?.[0] || item.topic || "未命名草稿";
    }

    function renderHistory(items) {
      list.innerHTML = "";
      empty.style.display = items.length ? "none" : "block";
      for (const item of items) {
        const node = document.createElement("article");
        node.className = "history-item";
        node.innerHTML = `
          <h2>${getTitle(item)}</h2>
          <div class="meta">ID: ${item.id || ""} · 创建时间: ${item.created_at || ""}</div>
          <div class="summary">${item.summary || ""}</div>
          <div class="actions">
            <button type="button" data-id="${item.id}">查看详情</button>
          </div>
        `;
        node.querySelector("button").addEventListener("click", async () => {
          const response = await fetch(`/agent/articles/drafts/${item.id}`);
          if (!response.ok) {
            alert(`读取历史失败: HTTP ${response.status}`);
            return;
          }
          const detail = await response.json();
          localStorage.setItem("wechat_agent_latest_result", JSON.stringify(detail));
          window.location.href = "/agent/result";
        });
        list.appendChild(node);
      }
    }

    async function loadHistory() {
      refreshButton.disabled = true;
      refreshButton.textContent = "加载中...";
      try {
        const response = await fetch("/agent/articles/drafts?limit=50");
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        const items = await response.json();
        renderHistory(items);
      } catch (error) {
        empty.textContent = `读取历史失败：${error.message}`;
        empty.style.display = "block";
      } finally {
        refreshButton.disabled = false;
        refreshButton.textContent = "刷新历史";
      }
    }

    refreshButton.addEventListener("click", loadHistory);
    clearHistoryButton.addEventListener("click", async () => {
      const confirmed = window.confirm("确定要清空所有历史草稿吗？这个操作不可恢复。");
      if (!confirmed) return;

      clearHistoryButton.disabled = true;
      clearHistoryButton.textContent = "正在清空...";
      try {
        const response = await fetch("/agent/articles/drafts", { method: "DELETE" });
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        const result = await response.json();
        localStorage.removeItem("wechat_agent_latest_result");
        list.innerHTML = "";
        empty.textContent = `已清空历史，共删除 ${result.deleted_count || 0} 条草稿。`;
        empty.style.display = "block";
      } catch (error) {
        empty.textContent = `清空历史失败：${error.message}`;
        empty.style.display = "block";
      } finally {
        clearHistoryButton.disabled = false;
        clearHistoryButton.textContent = "清空历史";
      }
    });
    loadHistory();
  </script>
</body>
</html>
"""


@app.get("/health", tags=["health"])
async def health_check() -> dict[str, str]:
    return {"status": "ok", "environment": settings.app_env}
