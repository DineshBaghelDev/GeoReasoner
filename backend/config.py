import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    plan_retries = 3
    model = "deepseek-llm-7b-chat"
    url = "http://127.0.0.1:1234/api/v0/chat/completions"
    # SECRET_KEY = os.getenv('SECRET_KEY')
    # Add all the rest