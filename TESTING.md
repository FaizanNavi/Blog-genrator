# 🧪 Testing Guide — AI Blog Generator v2

## Test 1: Graph Compilation (No API key)
```bash
python -c "from app.agents.orchestrator import BlogOrchestrator; o = BlogOrchestrator(); print('Blog Graph compiled!')"
```

## Test 2: Full Generation (Needs GROQ_API_KEY)
```bash
uvicorn app.main:app --reload --port 8004

curl -X POST http://localhost:8004/generate \
  -H "Content-Type: application/json" \
  -d '{"topic": "Top 5 Python libraries for AI in 2025"}'
```

## What to Show in Interviews
1. **Evaluator loop**: Show logs where Fact Checker sends post back for rewrite
2. **Quality scoring**: Show the structured JSON feedback
3. **SEO output**: Show the generated SEO metadata
