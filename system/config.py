import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    DB_TYPE: str = os.getenv("DB_TYPE", "sqlite")
    SUBJECT_DB_PATH: str = os.getenv("SUBJECT_DB_PATH", "data/subject.db")
    NETWORK_DB_PATH: str = os.getenv("NETWORK_DB_PATH", "data/network.db")
    SCHEDULE_HOUR: int = int(os.getenv("SCHEDULE_HOUR", "2"))
    SCHEDULE_MINUTE: int = int(os.getenv("SCHEDULE_MINUTE", "0"))
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

settings = Settings()