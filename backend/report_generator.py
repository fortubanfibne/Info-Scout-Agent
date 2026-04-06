"""
HawkFeedAI — Report Generator
Generates Markdown and HTML daily reports from AI analysis results.
"""

import datetime
import logging
import markdown

logger = logging.getLogger(__name__)

REPORT_TEMPLATE = """# 🦅 HawkFeedAI 每日热点日报

**📅 日期**: {date}
**📊 数据源**: {sources_summary}
**🔢 热点总数**: {total_items} 条

---

{ai_highlights}

---

## 📋 完整热点列表

{full_list}

---

> 🤖 本报告由 HawkFeedAI Agent 自动生成
> 🕐 生成时间: {generated_at}
"""


def generate_report(
    trends: list[dict],
    ai_highlights: str,
    sources_summary: str,
    report_date: datetime.date,
) -> dict:
    """
    Generate both Markdown and HTML report content.

    Returns dict:
      - markdown_content: str
      - html_content: str
      - total_items: int
      - sources_summary: str
      - ai_highlights: str
    """
    # Build full list grouped by source
    by_source: dict[str, list] = {}
    for t in trends:
        by_source.setdefault(t.get("source", "unknown"), []).append(t)

    full_list_parts = []
    for source, items in sorted(by_source.items()):
        full_list_parts.append(f"### 📡 {source.upper()}")
        for i, item in enumerate(items, 1):
            title = item.get("title", "Untitled")
            url = item.get("url", "#")
            score_str = f" ⭐ {item['score']}" if item.get("score") else ""
            summary = item.get("summary", "")
            line = f"{i}. [{title}]({url}){score_str}"
            if summary:
                line += f"\n   > {summary}"
            full_list_parts.append(line)
        full_list_parts.append("")

    full_list = "\n".join(full_list_parts)

    # Render Markdown
    markdown_content = REPORT_TEMPLATE.format(
        date=report_date.isoformat(),
        sources_summary=sources_summary,
        total_items=len(trends),
        ai_highlights=ai_highlights,
        full_list=full_list,
        generated_at=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    )

    # Convert to HTML
    html_content = _md_to_html(markdown_content)

    return {
        "report_date": report_date,
        "markdown_content": markdown_content,
        "html_content": html_content,
        "total_items": len(trends),
        "sources_summary": sources_summary,
        "ai_highlights": ai_highlights,
    }


def _md_to_html(md_text: str) -> str:
    """Convert Markdown to styled HTML with embedded CSS."""
    body_html = markdown.markdown(
        md_text,
        extensions=["tables", "fenced_code", "nl2br", "sane_lists"],
    )

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>HawkFeedAI 日报</title>
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    line-height: 1.7;
    color: #1a1a2e;
    background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
    min-height: 100vh;
    padding: 2rem;
  }}
  .container {{
    max-width: 900px;
    margin: 0 auto;
    background: rgba(255,255,255,0.95);
    border-radius: 16px;
    padding: 3rem;
    box-shadow: 0 20px 60px rgba(0,0,0,0.3);
  }}
  h1 {{
    font-size: 2rem;
    background: linear-gradient(135deg, #667eea, #764ba2);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 0.5rem;
  }}
  h2 {{
    color: #302b63;
    border-bottom: 2px solid #667eea;
    padding-bottom: 0.3rem;
    margin: 1.5rem 0 0.8rem;
  }}
  h3 {{ color: #764ba2; margin: 1rem 0 0.5rem; }}
  a {{ color: #667eea; text-decoration: none; }}
  a:hover {{ text-decoration: underline; }}
  blockquote {{
    border-left: 4px solid #667eea;
    padding: 0.5rem 1rem;
    margin: 0.5rem 0;
    background: #f8f9ff;
    border-radius: 0 8px 8px 0;
  }}
  ol, ul {{ padding-left: 1.5rem; }}
  li {{ margin: 0.3rem 0; }}
  hr {{ border: none; border-top: 1px solid #e0e0e0; margin: 1.5rem 0; }}
  strong {{ color: #302b63; }}
  code {{
    background: #f0f0f5;
    padding: 0.15rem 0.4rem;
    border-radius: 4px;
    font-size: 0.9em;
  }}
</style>
</head>
<body>
<div class="container">
{body_html}
</div>
</body>
</html>"""
