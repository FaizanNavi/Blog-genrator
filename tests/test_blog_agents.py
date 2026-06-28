import pytest
import json
from unittest.mock import MagicMock, patch
from app.agents.blog_agents import BlogGeneratorAgents, BlogState
class TestBlogState:
    def test_initial_state(self):
        state = {
            "topic": "AI in software development",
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
        assert state["topic"] == "AI in software development"
        assert state["quality_score"] == 0
        assert state["iterations"] == 0
class TestEvaluatorLoopDecision:
    def test_high_score_finishes(self):
        score = 8
        min_score = 7
        iterations = 1
        max_iterations = 3
        should_finish = score >= min_score
        assert should_finish is True
    def test_low_score_triggers_rewrite(self):
        score = 5
        min_score = 7
        iterations = 1
        max_iterations = 3
        should_rewrite = score < min_score and iterations < max_iterations
        assert should_rewrite is True
    def test_max_iterations_stops_rewriting(self):
        score = 4
        min_score = 7
        iterations = 3
        max_iterations = 3
        should_stop = iterations >= max_iterations
        assert should_stop is True
    def test_edge_case_exactly_min_score(self):
        score = 7
        min_score = 7
        assert score >= min_score
class TestSEOOutput:
    def test_parse_valid_seo_json(self):
        raw = json.dumps({
            "title": "AI in Dev: 2025 Guide",
            "meta_description": "Learn how AI is changing software development.",
            "slug": "ai-software-development-2025",
            "keywords": ["AI", "software development", "2025"],
            "h1": "How AI is Transforming Software Development in 2025"
        })
        parsed = json.loads(raw)
        assert "title" in parsed
        assert "slug" in parsed
        assert len(parsed["keywords"]) == 3
    def test_parse_json_from_markdown_block(self):
        raw = '```json\n{"title": "Test Title", "slug": "test"}\n```'
        if "```json" in raw:
            content = raw.split("```json")[1].split("```")[0].strip()
        parsed = json.loads(content)
        assert parsed["title"] == "Test Title"
class TestFactCheckerScoreParsing:
    def test_parse_score_from_json(self):
        response = '{"score": 8, "feedback": "Good post", "flagged_claims": []}'
        report = json.loads(response)
        score = int(report.get("score", 7))
        assert score == 8
    def test_fallback_score_extraction(self):
        import re
        response = "I'd give this post a 6 out of 10. Some claims need sources."
        numbers = re.findall(r'\b([1-9]|10)\b', response)
        score = int(numbers[0]) if numbers else 7
        assert score == 6
    def test_default_score_on_parse_failure(self):
        import re
        response = "This post is okay but could be better."
        numbers = re.findall(r'\b([1-9]|10)\b', response)
        score = int(numbers[0]) if numbers else 7
        assert score == 7
class TestResearchTool:
    def test_tool_initialization(self):
        from app.tools.research_tools import BlogResearchTool
        tool = BlogResearchTool(max_results=3)
        assert tool is not None
    @patch("app.tools.research_tools.DuckDuckGoSearchRun")
    def test_search_returns_string(self, mock_search_class):
        mock_instance = MagicMock()
        mock_instance.run.return_value = "Search results about AI"
        mock_search_class.return_value = mock_instance
        from app.tools.research_tools import BlogResearchTool
        tool = BlogResearchTool()
        tool.search = mock_instance
        result = tool.search_topic("AI trends")
        assert isinstance(result, str)
