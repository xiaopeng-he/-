import os; from dotenv import load_dotenv; load_dotenv()
class Config:
    DEEPSEEK_API_KEY=os.getenv("DEEPSEEK_API_KEY","")
    DEEPSEEK_BASE_URL=os.getenv("DEEPSEEK_BASE_URL","https://api.deepseek.com")
    DEEPSEEK_MODEL=os.getenv("DEEPSEEK_MODEL","deepseek-chat")
    HOST=os.getenv("HOST","0.0.0.0"); PORT=int(os.getenv("PORT","8009"))
    SECRET_KEY=os.getenv("SECRET_KEY","solopilot-secret")
    DB=os.getenv("DATABASE_URL",f"sqlite:///{os.path.dirname(os.path.dirname(__file__))}/data/solopilot.db")
config=Config()
