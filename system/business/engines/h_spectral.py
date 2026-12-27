# system/business/engines/h_spectral.py
import hashlib
import networkx as nx
from .spectral import fiedler_vector

def compute_h_spectral(node_id: str, graph_edges: list) -> str:
    print(f"[h_spectral] 计算谱坐标哈希, node_id={node_id}, edges数量={len(graph_edges)}")
    if not graph_edges:
        print("[h_spectral] 无边，返回孤立节点哈希")
        return hashlib.sha256(b"isolated").hexdigest()

    G = nx.Graph()
    G.add_edges_from(graph_edges)

    if not nx.is_connected(G):
        print("[h_spectral] 图不连通，添加虚拟根节点")
        virtual_root = "__VIRTUAL_ROOT__"
        G.add_node(virtual_root)
        for node in list(G.nodes()):
            if node != virtual_root and not list(G.neighbors(node)):
                G.add_edge(virtual_root, node)

    print("[h_spectral] 调用 fiedler_vector")
    vec = fiedler_vector(G)
    nodes = list(G.nodes())

    if node_id not in nodes:
        print("[h_spectral] node_id 不在图中，返回特殊哈希")
        return hashlib.sha256(b"not_in_graph").hexdigest()

    idx = nodes.index(node_id)
    comp = vec[idx]
    scaled = int((comp + 1) * 32767)
    hex_val = format(scaled, '04x')
    return hashlib.sha256(hex_val.encode()).hexdigest()