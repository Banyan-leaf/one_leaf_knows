import hashlib
from networkx import Graph
from typing import List, Tuple, Dict
from datetime import datetime

def wl_hash(subgraph: Graph, iterations: int = 3) -> str:
    """
    对子图执行 Weisfeiler-Lehman 迭代着色，返回最深层次规范化着色字符串。
    """
    if subgraph.number_of_nodes() == 0:
        return "isolated"

    # 初始化标签：使用节点索引或 UUID 作为初始特征
    labels = {node: str(node) for node in subgraph.nodes()}

    for _ in range(iterations):
        new_labels = {}
        for node in subgraph.nodes():
            # 收集邻居标签，排序后拼接
            neighbor_labels = sorted([labels[n] for n in subgraph.neighbors(node)])
            aggregated = labels[node] + "_" + "_".join(neighbor_labels)
            new_labels[node] = hashlib.sha256(aggregated.encode()).hexdigest()[:16]
        # 压缩为规范形式
        compressed = {}
        for node, h in new_labels.items():
            compressed[node] = hashlib.sha256(h.encode()).hexdigest()[:16]
        labels = compressed

    # 最终规范化：收集所有节点标签排序后拼接
    all_labels = sorted(labels.values())
    final = "_".join(all_labels)
    return hashlib.sha256(final.encode()).hexdigest()

def compute_h_neighbor(node_id: str, graph_edges: List[Tuple[str, str]]) -> str:
    """
    以 node_id 为中心提取一阶邻接子图，进行 WL 哈希。
    若节点孤立，则退化为基于当前时间戳的盐值。
    """
    G = Graph()
    G.add_edges_from(graph_edges)

    if node_id not in G:
        # 孤立节点：退化为时间戳盐值
        salt = datetime.now().isoformat()
        return hashlib.sha256(salt.encode()).hexdigest()

    # 提取一阶邻域子图（包含中心节点）
    neighbors = list(G.neighbors(node_id))
    sub_nodes = [node_id] + neighbors
    subgraph = G.subgraph(sub_nodes).copy()

    return wl_hash(subgraph)