import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = "Businessgenai"
    GEMINI_API_KEY = os.getenv("GOOGLE_API_KEY")