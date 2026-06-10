# 共享微信 HTML 规则

## 正文格式

- 正文文本必须是一段完整 HTML，使用 <section> 包裹全文。
- 正文文本只能使用这些标签：section、div、span、h2、h3、p、strong、em、ul、ol、li、figure、img、figcaption、pre、code、a、br。

## 禁止格式

正文文本中禁止使用：

- Markdown 标题符号，例如 #、##、###。
- Markdown 加粗，例如 **文本**。
- Markdown 列表符号作为正文结构，例如 - 项目。
- Markdown 代码围栏。
- Markdown 图片语法。
- Markdown 表格。

## 基础结构示例

<section>
<h2>面试官问：这个问题到底在问什么？</h2>
<p><strong>面试官问：</strong>...</p>
<p><strong>我回答：</strong>...</p>
<p><strong>面试官追问：</strong>...</p>
<p><strong>我修正理解：</strong>...</p>
<h2>简要回答</h2>
<p>...</p>
<h2>详细解析</h2>
<h3>第一层：先看它解决什么问题</h3>
<p>...</p>
<h2>重点回顾</h2>
<ul>
<li>...</li>
<li>...</li>
</ul>
</section>
