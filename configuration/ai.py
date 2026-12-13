import os

from dotenv import load_dotenv

load_dotenv()

AI_API_KEY = os.environ["API_KEY"]
AI_API_BASE = os.getenv("AI_API_BASE", "https://lite-llm.oceli.energy/v1")
AI_MODEL = os.getenv("AI_MODEL", "qwen3.8-flash-next-fp4-local")
AI_MAX_TOKENS = int(os.getenv("AI_MAX_TOKENS", "2048"))
AI_TEMPERATURE = float(os.getenv("AI_TEMPERATURE", "0.1"))
AI_TOP_P = float(os.getenv("AI_TOP_P", "0.8"))
