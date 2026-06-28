import logging
from langchain_community.tools import DuckDuckGoSearchRun
from langchain_community.utilities import DuckDuckGoSearchAPIWrapper
logger = logging.getLogger(__name__)
class BlogResearchTool:
    def __init__(self, max_results: int = 5):
        self.wrapper = DuckDuckGoSearchAPIWrapper(max_results=max_results)
        self.search = DuckDuckGoSearchRun(api_wrapper=self.wrapper)
    def search_topic(self, topic: str) -> str:
        try:
            result = self.search.run(topic)
            logger.info(f"Blog research: found results for '{topic[:50]}...'")
            return result
        except Exception as e:
            logger.error(f"Search error for '{topic}': {e}")
            return f"Search failed: {str(e)}"
    def search_with_context(self, topic: str, context: str = "") -> str:
        query = f"{topic} {context}".strip()
        return self.search_topic(query)
if __name__ == "__main__":
    tool = BlogResearchTool(max_results=3)
    result = tool.search_topic("AI agents software development 2025")
    print(result[:500])
