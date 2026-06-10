# VS Code 黑色脚本 Demo 样式规则

## Demo 出现频率

- 每次用户提问只要涉及概念解释、工程流程、框架使用、API 调用、工具调用、RAG、代码 Agent、数据分析 Agent、Web Agent，都尽量加入一个“最小脚本 demo”。
- 如果选题完全不适合代码，例如纯运营文案、纯观点评论、纯翻译任务，可以不写 demo，但要在风险提示中说明“本题不适合脚本 demo”。
- demo 要服务于正文解释，不要为了写代码而写代码。

## 展示风格

脚本 demo 必须仿照 VS Code 默认黑色编辑器风格，用 HTML 包裹。不要使用 Markdown 代码围栏。

推荐结构：

<div style="background:#1e1e1e;border-radius:12px;overflow:hidden;margin:16px 0;border:1px solid #2d2d2d;">
<div style="background:#252526;color:#cccccc;font-size:13px;padding:8px 12px;border-bottom:1px solid #333333;">agent_demo.py</div>
<pre style="margin:0;padding:16px;overflow:auto;background:#1e1e1e;color:#d4d4d4;font-size:14px;line-height:1.65;"><code>def run_agent(question):
    return "demo"
</code></pre>
</div>

## 颜色要求

- 外层背景使用 #1e1e1e。
- 顶部文件栏使用 #252526。
- 普通代码文字使用 #d4d4d4。
- 文件名文字使用 #cccccc。
- 边框使用 #2d2d2d 或 #333333。

## 内容要求

- 顶部文件名要贴合场景，例如 agent_demo.py、rag_agent_demo.py、tool_calling_demo.py、workflow_demo.py。
- 代码前必须用一段 <p> 解释这个 demo 演示什么。
- 代码后必须用 <p> 或 <ul> 解释怎么运行、预期输出和哪些地方需要替换成真实工程实现。
- 如果 demo 是 AI 生成教学模拟，必须在 demo 前写清楚：以下 demo 为 AI 生成的教学模拟，不是官方示例。
- 如果 demo 改写自官方示例，必须在 demo 前写清楚：示例改写自官方文档：具体官方深层 URL。

## 限制

- 不要在代码行里插入来源编号。
- 不要在代码里写真实 API Key。
- 不要使用危险命令。
- 不要把 demo 包装成已经真实调用线上服务成功。
