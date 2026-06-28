import os
from dotenv import load_dotenv
load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")
GROQ_BASE_URL = "https://api.groq.com/openai/v1"
MAX_REWRITE_CYCLES = int(os.getenv("MAX_REWRITE_CYCLES", "3"))
MIN_QUALITY_SCORE = int(os.getenv("MIN_QUALITY_SCORE", "7"))
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8004"))
