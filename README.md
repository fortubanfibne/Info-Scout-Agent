<![CDATA[<div align="center">

# 🦅 HawkFeedAI

**AI-Powered Multi-Source Tech Trend Aggregator & Daily Report Generator**

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Vue.js](https://img.shields.io/badge/Vue.js-3-4FC08D?style=for-the-badge&logo=vuedotjs&logoColor=white)](https://vuejs.org)
[![DeepSeek](https://img.shields.io/badge/DeepSeek-AI-blue?style=for-the-badge)](https://deepseek.com)
[![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE)

*自动抓取 Hacker News、GitHub Trending、TechCrunch、36kr 等多源科技热点，*
*通过 DeepSeek AI 进行智能分类与深度分析，生成精美日报并推送至飞书群。*

</div>

---

## ✨ 核心特性

| 特性 | 描述 |
|:---|:---|
| 🕷️ **多源并发抓取** | 异步抓取 5 大科技信息源（HN / GitHub / TechCrunch / 36kr / Product Hunt） |
| 🧠 **AI 智能分析** | 接入 DeepSeek 大模型，自动分类、提炼核心趋势、生成深度洞察 |
| 📊 **精美日报生成** | 输出 Markdown + 带深色渐变样式的 HTML 报告 |
| 🔔 **企业 IM 推送** | 飞书 Webhook 机器人自动推送卡片消息 |
| 📅 **定时调度** | APScheduler 每日自动执行全流程 |
| 🖥️ **Vue3 可视化看板** | 深色主题前端 Dashboard，实时浏览报告和热点 Feed |
| 🐳 **Docker 一键部署** | `docker compose up` 即可启动完整服务 |

---

## 🏗️ 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                      Vue3 Frontend (Vite)                   │
│              Dashboard │ Reports │ Live Trends              │
└────────────────────────────┬────────────────────────────────┘
                             │  HTTP (REST API)
┌────────────────────────────┴────────────────────────────────┐
│                    FastAPI Backend                           │
│  ┌──────────┐  ┌───────────┐  ┌──────────┐  ┌───────────┐ │
│  │ Scrapers │→│  Database  │→│ Analyzer │→│  Reporter  │  │
│  │ (httpx)  │  │ (SQLite)  │  │(DeepSeek)│  │ (Jinja2)  │  │
│  └──────────┘  └───────────┘  └──────────┘  └─────┬─────┘  │
│                                                    │        │
│  ┌──────────────┐  ┌────────────────────────┐     │        │
│  │  Scheduler   │  │       Pusher           │←────┘        │
│  │ (APScheduler)│  │  (Feishu / Email)      │              │
│  └──────────────┘  └────────────────────────┘              │
└─────────────────────────────────────────────────────────────┘

Data Sources:
  📰 Hacker News (Firebase API)
  🐙 GitHub Trending (HTML Parsing)
  📡 TechCrunch (RSS Feed)
  🇨🇳 36kr (HTML Parsing)
  🚀 Product Hunt (HTML Parsing)
```

---

## 🚀 快速启动

### 方式一：Docker 部署（推荐）

```bash
# 克隆项目
git clone https://github.com/your-username/HawkFeedAI.git
cd HawkFeedAI

# 配置环境变量
cp .env.example .env
# 编辑 .env，填入你的 DEEPSEEK_API_KEY

# 一键启动
docker compose up -d

# 访问
# 前端看板：http://localhost:5173
# API 文档：http://localhost:8000/docs
```

### 方式二：本地开发

```bash
# 1. 后端
cd HawkFeedAI
uv venv && .venv\Scripts\activate  # Windows
uv pip install -r requirements.txt
cp .env.example .env               # 填入 DEEPSEEK_API_KEY
python -m uvicorn backend.main:app --reload

# 2. 前端
cd frontend
npm install
npm run dev
```

### 手动触发一次分析

```bash
curl -X POST http://localhost:8000/api/trigger
```

---

## 📁 项目结构

```
HawkFeedAI/
├── backend/
│   ├── scrapers/          # 多源抓取引擎
│   │   ├── base.py        #   抽象基类 (httpx async)
│   │   ├── hackernews.py  #   Hacker News (Firebase API)
│   │   ├── github.py      #   GitHub Trending
│   │   ├── techcrunch.py  #   TechCrunch (RSS)
│   │   ├── kr36.py        #   36kr
│   │   └── producthunt.py #   Product Hunt
│   ├── analyzer.py        # DeepSeek AI 分析引擎
│   ├── report_generator.py# Markdown/HTML 报告生成
│   ├── pipeline.py        # 全流程编排器
│   ├── pusher.py          # 飞书/邮件推送
│   ├── scheduler.py       # APScheduler 定时任务
│   ├── database.py        # 异步 SQLAlchemy ORM
│   ├── models.py          # 数据模型 (TrendItem, DailyReport)
│   ├── config.py          # Pydantic Settings
│   ├── main.py            # FastAPI 入口
│   └── api/               # REST API 路由
│       ├── reports.py
│       └── trends.py
├── frontend/              # Vue3 + Vite 前端
│   └── src/
│       ├── pages/
│       │   ├── Dashboard.vue    # 数据统计首页
│       │   ├── Reports.vue      # 报告列表
│       │   ├── ReportDetail.vue # AI 分析详情
│       │   └── Trends.vue       # 实时热点 Feed
│       ├── router.ts
│       └── App.vue
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── .env.example
```

---

## 🛠️ 技术栈

| 层级 | 技术 | 用途 |
|:---|:---|:---|
| **后端框架** | FastAPI | REST API + 生命周期管理 |
| **数据抓取** | httpx + BeautifulSoup + feedparser | 异步并发多源抓取 |
| **数据库** | SQLite + aiosqlite + SQLAlchemy | 异步 ORM + 去重存储 |
| **AI 分析** | DeepSeek API (OpenAI SDK) | 趋势分类 + 深度洞察生成 |
| **报告渲染** | Jinja2 | Markdown → 精美 HTML |
| **定时调度** | APScheduler | 每日自动执行 Pipeline |
| **消息推送** | Feishu Webhook / Resend | 企业 IM + 邮件通知 |
| **前端** | Vue 3 + TypeScript + Vite | SPA 可视化看板 |
| **部署** | Docker + Docker Compose | 容器化一键部署 |

---

## 📡 API 接口

| Method | Endpoint | Description |
|:---|:---|:---|
| `POST` | `/api/trigger` | 手动触发一次完整 Pipeline |
| `GET` | `/api/reports/` | 获取历史报告列表 |
| `GET` | `/api/reports/{date}` | 获取指定日期报告 (JSON) |
| `GET` | `/api/reports/{date}/html` | 获取指定日期报告 (HTML) |
| `GET` | `/api/trends/` | 获取热点条目列表 |
| `GET` | `/api/trends/sources` | 获取数据源统计 |

---

## 📄 License

MIT License © 2026
]]>
