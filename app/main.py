import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from .agents.orchestrator import BlogOrchestrator
from .utils.config import HOST, PORT
logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
app = FastAPI(title="AI Blog Generator v2", description="6-agent blog pipeline with evaluator loop", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
orchestrator = BlogOrchestrator()
class BlogRequest(BaseModel):
    topic: str = Field(..., description="Blog topic")
    class Config:
        json_schema_extra = {"example": {"topic": "How AI agents are changing software development"}}
@app.get("/health")
async def health():
    return {"status": "ok", "service": "blog-generator"}
@app.post("/generate")
async def generate_blog(request: BlogRequest):
    if not request.topic.strip():
        raise HTTPException(status_code=400, detail="Topic cannot be empty")
    result = orchestrator.run(request.topic)
    return {
        "topic": request.topic,
        "blog_post": result.get("edited_draft", ""),
        "seo": result.get("seo_metadata", {}),
        "quality_score": result.get("quality_score"),
        "iterations": result.get("iterations", 0),
        "fact_check": result.get("fact_check_report", {})
    }
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host=HOST, port=PORT, reload=True)
