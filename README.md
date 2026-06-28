# 📝 AI Blog Generator v2

A 6-agent sequential pipeline with a **fact-checker loop** that rewrites weak sections automatically.

## 🎯 What This Does
Give it a topic → it researches, outlines, writes, edits, optimizes for SEO, and fact-checks the post. If the fact-checker scores it below 7/10, it sends it back for a targeted rewrite — up to 3 times.

## 🏗️ Architecture

```
Topic
  │
  ▼
┌──────────┐    ┌─────────┐    ┌────────┐    ┌────────┐    ┌─────┐    ┌─────────────┐
│ Research │ → │ Outline │ → │ Write  │ → │  Edit  │ → │ SEO │ → │ Fact-Check  │
└──────────┘    └─────────┘    └────────┘    └────────┘    └─────┘    └──────┬──────┘
                                    ▲                                          │
                                    └──────────── rewrite if score < 7 ────────┘
```

## 🛠️ Tech Stack
| Component | Technology |
|-----------|-----------|
| LLM | Groq (Llama 3.3 70B) - free tier |
| Orchestration | LangGraph state machine |
| Framework | FastAPI |

## 📁 Project Structure
```
P4-Blog-Generator/
├── app/
│   ├── main.py                  ← FastAPI server (port 8004)
│   ├── agents/
│   │   ├── blog_agents.py       ← All 6 agent implementations
│   │   └── orchestrator.py      ← LangGraph state machine
│   ├── tools/
│   └── utils/
│       └── config.py
├── streamlit_app.py             ← Quick UI for testing
├── .env.example
├── requirements.txt
└── README.md
```

## 🚀 Quick Start

```bash
cp .env.example .env
# Add your GROQ_API_KEY

# Terminal 1 — Backend
uvicorn app.main:app --port 8004 --reload

# Terminal 2 — UI
streamlit run streamlit_app.py
```

## 📐 API Endpoints
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/generate` | Topic → full blog post |
| GET | `/health` | Health check |

## 📝 Resume Bullet
> "Built AI Blog Generator v2 with 6-agent LangGraph pipeline — Research → Outline → Write → Edit → SEO → Fact-Check. Fact-checker scores the draft 1-10; scores below 7 trigger targeted rewrites (max 3 cycles). Outputs include SEO metadata (title, slug, meta description, keywords)."

## 📄 License
MIT
