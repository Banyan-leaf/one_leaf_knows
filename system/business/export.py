import os
from system.data_access.subject_repo import SubjectRepository
from system.data_access.graph_repo import GraphRepository
from system.data_access.network_repo import NetworkRepository
from system.storage.database import SubjectSession
from system.storage.models import Entity

def export_all_to_markdown(output_dir: str = "exports"):
    sr = SubjectRepository()
    gr = GraphRepository()

    session = SubjectSession()
    entities = session.query(Entity).all()
    session.close()

    os.makedirs(output_dir, exist_ok=True)

    for ent in entities:
        edges = gr.get_all_edges_of_node(ent.node_id)
        cited = [tgt for src, tgt in edges if src == ent.node_id]
        cited_by = [src for src, tgt in edges if tgt == ent.node_id]

        md = f"---\n"
        md += f"title: \"{ent.title or ent.node_id}\"\n"
        md += f"uuid: {ent.uuid}\n"
        md += f"node_id: {ent.node_id}\n"
        md += f"type: {ent.type}\n"
        md += f"tags: []\n"
        md += f"---\n\n"
        md += f"# {ent.title or ent.node_id}\n\n"
        md += f"**UUID:** `{ent.uuid}`\n\n"
        md += f"**学科指纹:** `{ent.g_sub[:16]}...`\n\n"
        md += f"## 核心内容\n\n{ent.core_text}\n\n"
        md += f"## 引用关系\n\n"
        if cited:
            md += "### 我引用了\n"
            for target in cited:
                md += f"- [[{target}]]\n"
        if cited_by:
            md += "### 引用了我的\n"
            for source in cited_by:
                md += f"- [[{source}]]\n"

        filename = f"{ent.node_id}.md"
        with open(os.path.join(output_dir, filename), "w", encoding="utf-8") as f:
            f.write(md)

    return len(entities)

def export_tensorflow_projector(output_dir: str = "exports_tf"):
    sr = SubjectRepository()
    nr = NetworkRepository()

    session = SubjectSession()
    entities = session.query(Entity).all()
    session.close()

    os.makedirs(output_dir, exist_ok=True)

    vectors_path = os.path.join(output_dir, "vectors.tsv")
    metadata_path = os.path.join(output_dir, "metadata.tsv")

    with open(vectors_path, "w", encoding="utf-8") as vf, \
         open(metadata_path, "w", encoding="utf-8") as mf:

        # 写 metadata 表头
        mf.write("uuid\ttitle\ttype\tnode_id\tcore_text\n")

        for ent in entities:
            # 获取最新 G_Net
            fp = nr.get_latest_by_uuid(ent.uuid)
            g_net = fp.g_net if fp else "0" * 64

            # 将 64 位十六进制字符串转换为 64 维浮点向量（每个 hex 字符 0-15 归一化到 0-1）
            vector = []
            for ch in g_net:
                val = int(ch, 16)
                vector.append(f"{val / 15.0:.6f}")  # 保留 6 位小数，便于阅读
            vf.write("\t".join(vector) + "\n")

            # 写元数据（core_text 截断防止过长）
            title = ent.title if ent.title else ent.node_id
            type_ = ent.type if ent.type else ""
            core_short = ent.core_text.replace("\n", " ").replace("\t", " ")[:80]
            mf.write(f"{ent.uuid}\t{title}\t{type_}\t{ent.node_id}\t{core_short}\n")

    return len(entities)