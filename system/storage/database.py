from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from system.config import settings
from system.storage.models import SubjectBase, NetworkBase

# 根据配置生成同步数据库 URL
if settings.DB_TYPE == "sqlite":
    subject_url = f"sqlite:///{settings.SUBJECT_DB_PATH}"
    network_url = f"sqlite:///{settings.NETWORK_DB_PATH}"
else:
    # PostgreSQL 等需在 .env 中提供完整连接字符串
    subject_url = settings.SUBJECT_DB_URL
    network_url = settings.NETWORK_DB_URL

# 创建同步引擎
subject_engine = create_engine(subject_url, echo=False)
network_engine = create_engine(network_url, echo=False)

# 会话工厂
SubjectSession = sessionmaker(bind=subject_engine)
NetworkSession = sessionmaker(bind=network_engine)

def init_databases():
    """创建所有表（开发环境使用）"""
    SubjectBase.metadata.create_all(subject_engine)
    NetworkBase.metadata.create_all(network_engine)