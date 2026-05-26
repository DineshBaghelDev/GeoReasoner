import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    plan_retries = 3
    model = os.getenv("MODEL_NAME", "deepseek-llm-7b-chat")
    url = os.getenv("MODEL_URL", "http://127.0.0.1:1234/api/v0/chat/completions")
    demo_mode = os.getenv("DEMO_MODE", "true").lower() == "true"
    # SECRET_KEY = os.getenv('SECRET_KEY')
    # Add all the rest