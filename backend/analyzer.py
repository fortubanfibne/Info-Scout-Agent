"""
HawkFeedAI — AI Analyzer
Uses DeepSeek API to analyze and summarize scraped trends into a daily digest.
"""

import logging
from typing import Optional
from openai import AsyncOpenAI
from .config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

# DeepSeek is OpenAI-compatible
client = AsyncOpenAI(
    api_key=settings.deepseek_api_key,
    base_url=settings.deepseek_base_url,
)

SYSTEM_PROMPT = """你是 HawkFeedAI 的 AI 分析师。你的任务是将来自多个平台（Hacker News、GitHub Trending、36kr、Product Hunt、TechCrunch）的热点新闻进行智能分析和总结。

你需要：
1. 按类别（AI/ML、开发工具、创业/产品、行业趋势）对热点进行分类
2. 提炼出今日最值得关注的 3-5 个核心话题
3. 为每个核心话题给出简短但有深度的分析（为什么值得关注、潜在影响）
4. 最后给出一段综合趋势洞察（50-100字）

输出格式要求：Markdown 格式，使用清晰的标题层级和列表。"""

ANALYZE_PROMPT_TEMPLATE = """以下是今日（{date}）从各平台抓取的热点内容：

{trends_text}

请对以上热点进行深度分析并生成一份专业的日报。"""


async def analyze_trends(trends: list[dict], date_str: str) -> dict:
    """
    Send trends to DeepSeek for AI analysis.
    Returns dict with:
      - ai_highlights: str  (main analysis text in Markdown)
      - sources_summary: str (brief stats per source)
    """
    # Group trends by source for display
    by_source: dict[str, list[dict]] = {}
    for item in trends:
        source = item.get("source", "unknown")
        by_source.setdefault(source, []).append(item)

    # Build source summary
    sources_summary_parts = []
    for source, items in by_source.items():
        sources_summary_parts.append(f"{source}: {len(items)} items")
    sources_summary = " | ".join(sources_summary_parts)

    # Build text for AI
    trends_text_parts = []
    for source, items in by_source.items():
        trends_text_parts.append(f"\n### 📡 {source.upper()}")
        for i, item in enumerate(items[:15], 1):
            line = f"{i}. **{item['title']}**"
            if item.get("summary"):
                line += f"\n   {item['summary']}"
            if item.get("url"):
                line += f"\n   🔗 {item['url']}"
            trends_text_parts.append(line)

    trends_text = "\n".join(trends_text_parts)

    # Call DeepSeek API
    if not settings.deepseek_api_key:
        logger.warning("DeepSeek API key not set, generating placeholder analysis.")
        return {
            "ai_highlights": _generate_placeholder_analysis(trends, date_str),
            "sources_summary": sources_summary,
        }

    try:
        response = await client.chat.completions.create(
            model=settings.deepseek_model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": ANALYZE_PROMPT_TEMPLATE.format(
                        date=date_str, trends_text=trends_text
                    ),
                },
            ],
            temperature=0.7,
            max_tokens=2000,
        )
        ai_highlights = response.choices[0].message.content
        logger.info(f"AI analysis completed. Tokens used: {response.usage.total_tokens}")
        return {
            "ai_highlights": ai_highlights,
            "sources_summary": sources_summary,
        }
    except Exception as e:
        logger.error(f"DeepSeek API error: {e}", exc_info=True)
        return {
            "ai_highlights": _generate_placeholder_analysis(trends, date_str),
            "sources_summary": sources_summary,
        }


def _generate_placeholder_analysis(trends: list[dict], date_str: str) -> str:
    """Fallback analysis when API is unavailable."""
    lines = [
        f"# 📊 HawkFeedAI 日报 — {date_str}",
        "",
        f"> ⚠️ AI 分析不可用（API Key 未配置），以下为原始热点汇总。",
        "",
        f"今日共抓取 **{len(trends)}** 条热点。",
        "",
    ]

    by_source: dict[str, list] = {}
    for t in trends:
        by_source.setdefault(t.get("source", "unknown"), []).append(t)

    for source, items in by_source.items():
        lines.append(f"## 📡 {source.upper()} ({len(items)} 条)")
        for i, item in enumerate(items[:10], 1):
            lines.append(f"{i}. [{item['title']}]({item.get('url', '#')})")
        lines.append("")

    return "\n".join(lines)
