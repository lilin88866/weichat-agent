# 共享来源查阅规则

## 来源范围

- 默认主流内容源只允许来自这两个策略文件：
- app/strategy/agent_official_docs.json
- app/strategy/content_sources.json

## 查阅方式

- 写 AI Agent 前沿、框架、协议、工具调用、RAG Agent、代码 Agent、数据分析 Agent、Web Agent 时，优先只从这两个策略文件列出的 URL 查阅和引用。
- agent_official_docs.json 优先用于官方文档、SDK、API、协议、生产化能力和代码 demo。
- content_sources.json 优先用于主流官网、博客、产品更新、选题方向和补充材料。
- 查阅官方文档时不能只停留在主页 URL。必须根据来源的 url、related_urls、文档导航、站内链接和建议关键词，继续定位到和选题最相关的深层页面，例如 quickstart、agents、tools、function calling、MCP、workflow、examples、cookbook、deployment、observability。
- 英文官方文档可以用英文关键词在官方站点内查找深层文档；最终输出给用户时翻译成中文。
- 查找文章配图时也必须优先从这些官方深层页面获取，不要把主页图、社交分享图、logo、banner 当成正文解释图。

## 禁止事项

- 不要引用两个策略文件之外的未知网站作为默认来源。
- 如果没有实际打开或获得深层页面内容，不能把主页当作已经查到的具体证据。
- 不要把没有正文证据的配置来源写成已经查到的最新结论；只能写“配置来源匹配，建议人工打开官方文档深层链接补充最新材料”。

## 来源输出

- 用户手动提供的额外来源可以使用，但必须标注“获取方式：用户手动提供”。
- 微信富文本正文中不要出现引用编号、引用链接或锚点，例如不要出现 [1]、[2]、<a href="#source-1">[1]</a>、<a id="source-1"></a>。
- 微信富文本正文中不要出现“参考来源”“内容出处与获取方式”“来源链接”“配置来源匹配”“建议搜索关键词”等原始查询信息。
- 微信富文本正文只保留面向读者的自然讲解、图片解释和代码 demo。
- 所有来源、获取方式、搜索关键词、匹配原因、官方深层 URL 只写在顶层“来源链接”栏目中，不要写进“正文文本”。
- 没有明确来源的判断只能写“待核实”，不能伪装成官网结论。
- 来源链接栏目必须列出全部来源，每条包含：来源编号、标题，完整 URL，来源名称，获取方式：xxx，搜索关键词或匹配原因：xxx。
- 如果来源来自策略文件，获取方式必须明确写出具体文件名：app/strategy/agent_official_docs.json 配置匹配 或 app/strategy/content_sources.json 配置匹配。
