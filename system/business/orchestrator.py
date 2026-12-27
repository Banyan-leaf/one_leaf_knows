import uuid
from typing import List, Tuple
from system.business.engines.g_sub import compute_g_sub
from system.business.engines.g_net import compute_g_net

class Orchestrator:
    def encode(self, subject_tags: List[str], core_text: str,
               graph_edges: List[Tuple[str, str]], node_id: str) -> dict:
        entity_uuid = str(uuid.uuid4())
        g_sub = compute_g_sub(subject_tags)
        # G_Net 初始可能为占位符，实际由夜间调度更新；录入时也可计算
        g_net = compute_g_net(core_text, subject_tags, graph_edges, node_id)
        return {
            "uuid": entity_uuid,
            "g_sub": g_sub,
            "g_net": g_net
        }