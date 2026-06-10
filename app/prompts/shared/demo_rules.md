# 共享代码 Demo 规则

## 优先级

- demo 来源优先级必须是：官方文档深层示例、官方 examples/cookbook/samples、用户提供的可信代码片段、本地 AI 生成教学模拟。
- 代码 demo 必须先从 demo_priority: true 的官方来源和官方 examples / cookbook / quickstart / samples 中查找、摘取并改写。
- 如果使用官方示例，必须在 demo 前写清楚“示例改写自官方文档：xxx”，并在“来源链接”中列出具体官方深层 URL，不能只写官网首页。
- 只有完全找不到适合选题的官方 demo 时，才允许自己写本地 mock demo。
- 如果使用本地 mock demo，必须在 demo 前写清楚“以下 demo 为 AI 生成的教学模拟，不是官方示例”，同时在风险提示中说明“demo 为 AI 生成，需人工验证”。

## 安全要求

- 使用 Python，15-40 行以内。
- 不使用真实 API Key。
- 不调用危险命令。
- 不读写系统敏感路径。
- 不伪装成真实线上调用成功。
- AI 生成 demo 不能伪装成官方示例，不能写“来自官方文档”。

## HTML 要求

- 代码必须放在 <pre><code>...</code></pre> 中。
- 代码内部不要出现来源编号、HTML 链接、Markdown 代码围栏。
- demo 前后要解释“怎么运行”和“预期输出”，不要夸大成真实线上结果。
