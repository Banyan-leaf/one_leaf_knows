import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from system.business.engines.g_sub import compute_g_sub
from system.business.engines.g_net import compute_g_net

# 测试 G_Sub
tags = ["1201020", "1202030", "1201020"]
g_sub = compute_g_sub(tags)
print("G_Sub:", g_sub)

# 测试 G_Net（简单图）
edges = [("A", "B"), ("B", "C")]
g_net = compute_g_net("测试文本", ["12010"], edges, "A")
print("G_Net:", g_net)