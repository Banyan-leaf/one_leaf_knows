import uuid
from datetime import date, datetime
from sqlalchemy import Column, String, Text, Integer, Date, DateTime, UniqueConstraint
from sqlalchemy.orm import declarative_base

SubjectBase = declarative_base()
NetworkBase = declarative_base()

class Entity(SubjectBase):
    __tablename__ = "entities"

    uuid = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    node_id = Column(String(100), unique=True, nullable=False, index=True)
    title = Column(String(200), default="")
    type = Column(String(50), default="")
    g_sub = Column(String(64), nullable=False, index=True)
    core_text = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class NetworkFingerprint(NetworkBase):
    __tablename__ = "network_fingerprints"

    id = Column(Integer, primary_key=True, autoincrement=True)
    entity_uuid = Column(String(36), nullable=False, index=True)
    core_text = Column(Text, nullable=False)
    g_net = Column(String(64), nullable=False, index=True)
    version = Column(Integer, nullable=False, default=1)
    snapshot_date = Column(Date, default=date.today)
    computed_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint('entity_uuid', 'version', name='uq_entity_version'),
    )

class GraphEdge(NetworkBase):
    __tablename__ = "graph_edges"

    id = Column(Integer, primary_key=True, autoincrement=True)
    source_uuid = Column(String(100), nullable=False, index=True)
    target_uuid = Column(String(100), nullable=False, index=True)
    edge_type = Column(String(50), default="reference")

class TaskLog(NetworkBase):
    __tablename__ = "task_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    task_name = Column(String(100), nullable=False)
    status = Column(String(20), nullable=False)
    started_at = Column(DateTime, default=datetime.utcnow)
    finished_at = Column(DateTime, nullable=True)
    detail = Column(Text)