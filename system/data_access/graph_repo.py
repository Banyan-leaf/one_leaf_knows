from system.storage.database import NetworkSession
from system.storage.models import GraphEdge

class GraphRepository:
    def add_edges(self, edges: list[tuple[str, str]]):
        session = NetworkSession()
        try:
            for src, tgt in edges:
                edge = GraphEdge(source_uuid=src, target_uuid=tgt)
                session.add(edge)
            session.commit()
        finally:
            session.close()

    def get_neighbors(self, node_id: str) -> list[str]:
        session = NetworkSession()
        try:
            outgoing = session.query(GraphEdge.target_uuid).filter_by(source_uuid=node_id).all()
            incoming = session.query(GraphEdge.source_uuid).filter_by(target_uuid=node_id).all()
            return [r[0] for r in outgoing] + [r[0] for r in incoming]
        finally:
            session.close()

    def get_all_edges_of_node(self, node_id: str) -> list:
        session = NetworkSession()
        try:
            edges = session.query(GraphEdge).filter(
                (GraphEdge.source_uuid == node_id) | (GraphEdge.target_uuid == node_id)
            ).all()
            return [(e.source_uuid, e.target_uuid) for e in edges]
        finally:
            session.close()

    def delete_edges_of_node(self, node_id: str):
        session = NetworkSession()
        try:
            session.query(GraphEdge).filter(
                (GraphEdge.source_uuid == node_id) | (GraphEdge.target_uuid == node_id)
            ).delete()
            session.commit()
        finally:
            session.close()