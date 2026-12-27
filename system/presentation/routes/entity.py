import traceback
from fastapi import APIRouter, HTTPException
from system.data_access.subject_repo import SubjectRepository
from system.data_access.network_repo import NetworkRepository
from system.data_access.graph_repo import GraphRepository
from system.business.orchestrator import Orchestrator
from system.business.validators import validate_subject_tags
from system.presentation.schemas.entity_dto import (
    EncodeRequest, EncodeResponse, EntityDetail, NetworkStatus
)
from system.storage.database import NetworkSession
from system.storage.models import GraphEdge

router = APIRouter(prefix="/api/v2/entity")
orchestrator = Orchestrator()
subject_repo = SubjectRepository()
network_repo = NetworkRepository()
graph_repo = GraphRepository()

def normalize_edges(node_id: str, edges: list[list[str]]) -> list[list[str]]:
    normalized = []
    for src, tgt in edges:
        if src == node_id:
            normalized.append([src, tgt])
        elif tgt == node_id:
            normalized.append([tgt, src])
        else:
            normalized.append([src, tgt])
    return normalized

@router.post("/encode", response_model=EncodeResponse)
def encode(req: EncodeRequest):
    try:
        print("[API] 收到编码请求:", req.dict())

        # 学科标签预检
        valid, msg = validate_subject_tags(req.subject_tags)
        if not valid:
            raise HTTPException(status_code=422, detail=msg)

        edges = normalize_edges(req.node_id, req.graph_edges)
        print("[API] 规范化后的边:", edges)

        result = orchestrator.encode(
            subject_tags=req.subject_tags,
            core_text=req.core_text,
            graph_edges=edges,
            node_id=req.node_id
        )
        print("[API] 编码完成, UUID:", result["uuid"])

        uuid = result["uuid"]
        g_sub = result["g_sub"]
        g_net = result["g_net"]

        # 提取标题和类型
        title = req.title.strip() if req.title.strip() else req.core_text.split('\n')[0][:50]
        entity_type = req.type.strip() if req.type.strip() else ""

        subject_repo.create_entity(uuid, req.node_id, title, entity_type, g_sub, req.core_text)
        print("[API] 已写入学科库")

        network_repo.create_fingerprint(uuid, req.core_text, g_net, version=1)
        print("[API] 已写入网络指纹（含核心文本）")

        if edges:
            graph_repo.add_edges(edges)
            print("[API] 已写入图边（有向）")

        return EncodeResponse(
            uuid=uuid,
            g_sub=g_sub,
            g_net=g_net,
            g_net_status="computed"
        )
    except HTTPException:
        raise
    except Exception as e:
        print("[API] 编码过程中发生错误:")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{uuid}", response_model=EntityDetail)
def get_entity(uuid: str):
    entity = subject_repo.get_by_uuid(uuid)
    if not entity:
        raise HTTPException(404, "Entity not found")

    fp = network_repo.get_latest_by_uuid(uuid)
    neighbors = graph_repo.get_neighbors(entity.node_id)

    return EntityDetail(
        uuid=entity.uuid,
        title=entity.title,
        type=entity.type,
        g_sub=entity.g_sub,
        core_text=entity.core_text,
        created_at=entity.created_at,
        g_net=fp.g_net if fp else None,
        g_net_version=fp.version if fp else None,
        snapshot_date=str(fp.snapshot_date) if fp else None,
        neighbors=neighbors
    )

@router.get("/{uuid}/graph")
def get_graph(uuid: str):
    entity = subject_repo.get_by_uuid(uuid)
    if not entity:
        raise HTTPException(404, "Entity not found")
    center_node_id = entity.node_id

    session = NetworkSession()
    try:
        edges = session.query(GraphEdge).filter(
            (GraphEdge.source_uuid == center_node_id) | (GraphEdge.target_uuid == center_node_id)
        ).all()

        node_ids = set()
        for e in edges:
            node_ids.add(e.source_uuid)
            node_ids.add(e.target_uuid)

        nodes = []
        for nid in node_ids:
            ent = subject_repo.get_by_node_id(nid)
            label = ent.title if ent and ent.title else (ent.core_text[:20] if ent else nid[:8])
            nodes.append({"id": nid, "label": label})

        edge_list = []
        for e in edges:
            edge_list.append({
                "from": e.source_uuid,
                "to": e.target_uuid,
                "arrows": "to"
            })

        return {"nodes": nodes, "edges": edge_list}
    finally:
        session.close()

@router.get("/{uuid}/network", response_model=NetworkStatus)
def get_network(uuid: str):
    fp = network_repo.get_latest_by_uuid(uuid)
    if fp:
        return NetworkStatus(
            uuid=uuid,
            g_net=fp.g_net,
            version=fp.version,
            status="computed",
            updated_at=fp.computed_at
        )
    else:
        return NetworkStatus(
            uuid=uuid,
            g_net=None,
            version=None,
            status="pending",
            updated_at=None
        )

@router.get("/{uuid}/status", response_model=NetworkStatus)
def get_status(uuid: str):
    return get_network(uuid)