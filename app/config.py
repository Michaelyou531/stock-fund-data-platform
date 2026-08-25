import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    DB_TYPE = os.getenv("DB_TYPE", "sqlite")
    SQLITE_PATH = os.getenv("SQLITE_PATH", "./stock_system.db")

    MYSQL_HOST = os.getenv("MYSQL_HOST", "127.0.0.1")
    MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
    MYSQL_USER = os.getenv("MYSQL_USER", "root")
    MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
    MYSQL_DB = os.getenv("MYSQL_DB", "stock_system")

    TUSHARE_TOKEN = os.getenv("TUSHARE_TOKEN", "")
    DEFAULT_DATA_SOURCE = os.getenv("DEFAULT_DATA_SOURCE", "tushare")

    LLM_MODEL = os.getenv("LLM_MODEL", "qwen2.5:1.5b")
    OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
    HOT_DATA_KEEP_DAYS = int(os.getenv("HOT_DATA_KEEP_DAYS", "3"))

settings = Settings()
