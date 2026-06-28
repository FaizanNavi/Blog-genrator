import logging
from langgraph.graph import StateGraph, END
from .blog_agents import BlogGeneratorAgents, BlogState
from ..utils.config import MAX_REWRITE_CYCLES, MIN_QUALITY_SCORE
logger = logging.getLogger(__name__)
class BlogOrchestrator:
    def __init__(self):
        self.agents = BlogGeneratorAgents()
        self.workflow = self._create_workflow()
    def _create_workflow(self):
        workflow = StateGraph(BlogState)
        workflow.add_node("research", self.agents.research_agent)
        workflow.add_node("outline", self.agents.outline_agent)
        workflow.add_node("write", self.agents.writer_agent)
        workflow.add_node("edit", self.agents.editor_agent)
        workflow.add_node("seo", self.agents.seo_agent)
        workflow.add_node("fact_check", self.agents.fact_checker_agent)
        workflow.set_entry_point("research")
        workflow.add_edge("research", "outline")
        workflow.add_edge("outline", "write")
        workflow.add_edge("write", "edit")
        workflow.add_edge("edit", "seo")
        workflow.add_edge("seo", "fact_check")
        workflow.add_conditional_edges(
            "fact_check",
            self._should_rewrite,
            {"rewrite": "write", "done": END}
        )
        return workflow.compile()
    def _should_rewrite(self, state: BlogState) -> str:
        score = state.get("quality_score", 0)
        iterations = state.get("iterations", 0)
        if score >= MIN_QUALITY_SCORE:
            logger.info(f"Quality score {score} >= {MIN_QUALITY_SCORE} - APPROVED")
            return "done"
        if iterations >= MAX_REWRITE_CYCLES:
            logger.info(f"Max rewrites ({MAX_REWRITE_CYCLES}) reached - publishing anyway")
            return "done"
        logger.info(f"Quality score {score} < {MIN_QUALITY_SCORE} - sending back for rewrite")
        return "rewrite"
    def run(self, topic: str) -> dict:
        initial_state = {
            "topic": topic,
            "research_notes": "",
            "outline": "",
            "draft": "",
            "edited_draft": "",
            "seo_metadata": {},
            "fact_check_report": {},
            "quality_score": 0,
            "rewrite_instructions": "",
            "iterations": 0,
            "status": "Starting..."
        }
        return self.workflow.invoke(initial_state)
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    orchestrator = BlogOrchestrator()
    print("Blog Graph compiled successfully!")
