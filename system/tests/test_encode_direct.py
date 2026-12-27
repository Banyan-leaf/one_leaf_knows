#!/usr/bin/env python3
"""
直接测试编码链路（无需 HTTP 服务）
位置：system/tests/test_encode_direct.py
运行：cd ~/Documents/one_leaf_knows && python3 system/tests/test_encode_direct.py
"""

import sys
import os
import traceback

# 将项目根目录加入 Python 路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))

from system.business.orchestrator import Orchestrator
from system.data_access.subject_repo import SubjectRepository
from system.data_access.network_repo import NetworkRepository
from system.data_access.graph_repo import GraphRepository
from system.storage.database import init_databases

def main():
    # 1. 确保数据库和表已创建
    init_databases()

    # 2. 准备测试输入
    tags = ["1201020", "1202030"]
    core_text = "一种基于图神经网络的知识推理方法"
    edges = [["n1", "n2"], ["n2", "n3"]]
    node_id = "n1"

    try:
        # 3. 调用编码编排器
        orch = Orchestrator()
        result = orch.encode(tags, core_text, edges, node_id)
        print("✅ 编码成功:")
        print(f"   UUID: {result['uuid']}")
        print(f"   G_Sub: {result['g_sub']}")
        print(f"   G_Net: {result['g_net']}")

        # 4. 持久化到数据库
        sr = SubjectRepository()
        nr = NetworkRepository()
        gr = GraphRepository()

        sr.create_entity(result["uuid"], result["g_sub"], core_text)
        nr.create_fingerprint(result["uuid"], result["g_net"], version=1)
        gr.add_edges(edges)

        print("✅ 数据已写入 subject.db 和 network.db")

        # 5. 验证查询
        entity = sr.get_by_uuid(result["uuid"])
        if entity:
            print(f"✅ 学科库查询成功: {entity.g_sub[:16]}...")
        fingerprint = nr.get_latest_by_uuid(result["uuid"])
        if fingerprint:
            print(f"✅ 网络库查询成功: {fingerprint.g_net[:16]}...")
        neighbors = gr.get_neighbors("n1")
        print(f"✅ 邻居查询: {neighbors}")

    except Exception:
        print("❌ 发生错误：")
        traceback.print_exc()

if __name__ == "__main__":
    main()