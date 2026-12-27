# system/business/engines/g_net.py
from gmssl import sm3
from typing import List, Tuple
from .h_content import compute_h_content
from .h_neighbor import compute_h_neighbor
from .h_spectral import compute_h_spectral

def compute_g_net(core_text: str, subject_tags: List[str],
                  graph_edges: List[Tuple[str, str]], node_id: str) -> str:
    print("[g_net] 开始计算 G_Net")
    h_cont = compute_h_content(core_text, subject_tags)
    print("[g_net] H_Content 完成")
    h_neigh = compute_h_neighbor(node_id, graph_edges)
    print("[g_net] H_Neighbor 完成")
    h_spec = compute_h_spectral(node_id, graph_edges)
    print("[g_net] H_Spectral 完成")

    concatenated_str = h_cont + h_neigh + h_spec
    msg_bytes = concatenated_str.encode('utf-8')
    msg_list = list(msg_bytes)
    hash_hex = sm3.sm3_hash(msg_list)
    print("[g_net] G_Net 计算完成")
    return hash_hex