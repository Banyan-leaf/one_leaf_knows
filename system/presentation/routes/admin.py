from fastapi import APIRouter, HTTPException, Query
from system.data_access.subject_repo import SubjectRepository
from system.data_access.network_repo import NetworkRepository
from system.data_access.graph_repo import GraphRepository
from system.business.export import export_all_to_markdown, export_tensorflow_projector

router = APIRouter(prefix="/api/v2/admin")
subject_repo = SubjectRepository()
network_repo = NetworkRepository()
graph_repo = GraphRepository()

@router.get("/search")
def search(q: str = Query(..., min_length=1)):
    entities = subject_repo.search(q)
    return [
        {
            "uuid": e.uuid,
            "node_id": e.node_id,
            "title": e.title,
            "type": e.type,
            "core_text": e.core_text[:50] + ("..." if len(e.core_text) > 50 else ""),
            "g_sub": e.g_sub[:16] + "...",
            "created_at": str(e.created_at)
        }
        for e in entities
    ]

@router.delete("/entity/{uuid}")
def delete_entity(uuid: str):
    entity = subject_repo.get_by_uuid(uuid)
    if not entity:
        raise HTTPException(404, "实体不存在")

    node_id = entity.node_id
    related_edges = graph_repo.get_all_edges_of_node(node_id)

    network_repo.delete_all_fingerprints_by_entity(uuid)
    graph_repo.delete_edges_of_node(node_id)
    subject_repo.delete_by_uuid(uuid)

    return {
        "deleted_uuid": uuid,
        "node_id": node_id,
        "removed_edges_count": len(related_edges)
    }

@router.post("/export/markdown")
def export_markdown(output_dir: str = "exports"):
    count = export_all_to_markdown(output_dir)
    return {"status": "done", "exported_count": count, "directory": output_dir}

@router.post("/export/tensorflow")
def export_tensorflow(output_dir: str = "exports_tf"):
    count = export_tensorflow_projector(output_dir)
    return {
        "status": "done",
        "exported_count": count,
        "directory": output_dir,
        "note": "请将 exports_tf/vectors.tsv 和 exports_tf/metadata.tsv 上传至 https://projector.tensorflow.org"
    }