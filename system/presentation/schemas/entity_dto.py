from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class EncodeRequest(BaseModel):
    title: str = ""
    type: str = ""
    subject_tags: List[str]
    core_text: str
    graph_edges: List[List[str]] = []
    node_id: str

class EncodeResponse(BaseModel):
    uuid: str
    g_sub: str
    g_net: str
    g_net_status: str

class EntityDetail(BaseModel):
    uuid: str
    title: str = ""
    type: str = ""
    g_sub: str
    core_text: str
    created_at: datetime
    g_net: Optional[str] = None
    g_net_version: Optional[int] = None
    snapshot_date: Optional[str] = None
    neighbors: List[str] = []

class NetworkStatus(BaseModel):
    uuid: str
    g_net: Optional[str]
    version: Optional[int]
    status: str
    updated_at: Optional[datetime]