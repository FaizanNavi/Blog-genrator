import os
import re
import json
import logging
from typing import Dict, Any, TypedDict, List
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from ..utils.config import GROQ_API_KEY, LLM_MODEL, GROQ_BASE_URL
logger = logging.getLogger(__name__)
class BlogState(TypedDict):
    topic: str
    research_notes: str
    outline: str
    draft: str
    edited_draft: str
    seo_metadata: Dict[str, str]
    fact_check_report: Dict[str, Any]
    quality_score: int
    rewrite_instructions: str
    iterations: int
    status: str
class BlogGeneratorAgents:
    def __init__(self):
        self.llm = ChatOpenAI(
            model=LLM_MODEL,
            openai_api_key=GROQ_API_KEY,
            openai_api_base=GROQ_BASE_URL,
            temperature=0.4,
        )
    def research_agent(self, state: BlogState) -> Dict[str, Any]:
        logger.info(f"Research Agent: researching '{state['topic']}'")
        prompt = ChatPromptTemplate.from_template(
            "Research the topic '{topic}' for a blog post. Provide:\n"
            "1. Key facts and statistics (with approximate sources)\n"
            "2. Main arguments or perspectives\n"
            "3. Recent developments or trends\n"
            "4. Potential counterarguments\n\n"
            "Be factual and specific. Include numbers where possible."
        )
        response = (prompt | self.llm).invoke({"topic": state["topic"]})
        return {"research_notes": response.content, "status": "Research complete"}
    def outline_agent(self, state: BlogState) -> Dict[str, Any]:
        logger.info("Outline Agent: creating structure")
        prompt = ChatPromptTemplate.from_template(
            "Create a blog post outline based on these research notes:\n\n{notes}\n\n"
            "Structure:\n"
            "- H1: Main title\n"
            "- 5-7 H2 sections\n"
            "- For each H2: 2-3 bullet points of what to cover\n"
            "- Target word count per section: 150-300 words\n"
            "- Total target: 1200-2000 words"
        )
        response = (prompt | self.llm).invoke({"notes": state["research_notes"]})
        return {"outline": response.content, "status": "Outline complete"}
    def writer_agent(self, state: BlogState) -> Dict[str, Any]:
        iteration = state.get("iterations", 0)
        if iteration > 0 and state.get("rewrite_instructions"):
            logger.info(f"Writer Agent: REWRITING (attempt {iteration + 1})")
            prompt = ChatPromptTemplate.from_template(
                "Rewrite this blog post based on the fact-checker's feedback.\n\n"
                "Original draft:\n{draft}\n\n"
                "Feedback to address:\n{feedback}\n\n"
                "Research notes (for accuracy):\n{notes}\n\n"
                "Fix the issues mentioned in the feedback. Keep the overall structure."
            )
            response = (prompt | self.llm).invoke({
                "draft": state["draft"],
                "feedback": state["rewrite_instructions"],
                "notes": state["research_notes"]
            })
        else:
            logger.info("Writer Agent: writing first draft")
            prompt = ChatPromptTemplate.from_template(
                "Write a complete blog post following this outline:\n\n{outline}\n\n"
                "Research notes:\n{notes}\n\n"
                "Rules:\n"
                "- Use the research notes for factual claims\n"
                "- Cite sources where possible\n"
                "- No filler content or placeholder text\n"
                "- Active voice, clear and engaging\n"
                "- Target: 1200-2000 words"
            )
            response = (prompt | self.llm).invoke({
                "outline": state["outline"],
                "notes": state["research_notes"]
            })
        return {"draft": response.content, "status": f"Draft complete (attempt {iteration + 1})"}
    def editor_agent(self, state: BlogState) -> Dict[str, Any]:
        logger.info("Editor Agent: polishing draft")
        prompt = ChatPromptTemplate.from_template(
            "Edit this blog post for clarity, tone, and flow:\n\n{draft}\n\n"
            "Rules:\n"
            "- Fix grammar and readability\n"
            "- Improve transitions between sections\n"
            "- Remove redundancy\n"
            "- Do NOT change facts, numbers, or citations\n"
            "- Keep the same structure and headings"
        )
        response = (prompt | self.llm).invoke({"draft": state["draft"]})
        return {"edited_draft": response.content, "status": "Editing complete"}
    def seo_agent(self, state: BlogState) -> Dict[str, Any]:
        logger.info("SEO Agent: optimizing metadata")
        prompt = ChatPromptTemplate.from_template(
            "Generate SEO metadata for this blog post:\n\n{post}\n\n"
            "Return a JSON object with:\n"
            '{{"title": "SEO-optimized title (50-60 chars)",\n'
            '"meta_description": "compelling description (150-160 chars)",\n'
            '"slug": "url-friendly-slug",\n'
            '"keywords": ["keyword1", "keyword2", "keyword3"],\n'
            '"h1": "main heading"}}\n'
            "Return ONLY the JSON."
        )
        response = (prompt | self.llm).invoke({"post": state["edited_draft"]})
        try:
            content = response.content.strip()
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()
            seo_data = json.loads(content)
        except (json.JSONDecodeError, IndexError):
            seo_data = {"raw_response": response.content}
        return {"seo_metadata": seo_data, "status": "SEO optimization complete"}
    def fact_checker_agent(self, state: BlogState) -> Dict[str, Any]:
        logger.info("Fact Checker: verifying claims")
        prompt = ChatPromptTemplate.from_template(
            "Fact-check this blog post against the original research:\n\n"
            "Blog post:\n{post}\n\n"
            "Research notes:\n{notes}\n\n"
            "Score the post from 1-10 on:\n"
            "- Factual accuracy\n"
            "- Source attribution\n"
            "- Completeness\n"
            "- No hallucinated claims\n\n"
            "Return a JSON object:\n"
            '{{"score": 8,\n'
            '"feedback": "overall assessment",\n'
            '"flagged_claims": ["claim with no source"],\n'
            '"rewrite_instructions": "specific changes needed"}}\n'
            "Return ONLY the JSON."
        )
        response = (prompt | self.llm).invoke({
            "post": state["edited_draft"],
            "notes": state["research_notes"]
        })
        try:
            content = response.content.strip()
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()
            report = json.loads(content)
            score = int(report.get("score", 7))
        except (json.JSONDecodeError, ValueError, IndexError):
            numbers = re.findall(r'\b([1-9]|10)\b', response.content)
            score = int(numbers[0]) if numbers else 7
            report = {"feedback": response.content, "score": score}
        logger.info(f"Fact Checker: score = {score}/10")
        return {
            "fact_check_report": report,
            "quality_score": score,
            "rewrite_instructions": report.get("rewrite_instructions", ""),
            "iterations": state.get("iterations", 0) + 1,
            "status": f"Fact-check score: {score}/10"
        }
