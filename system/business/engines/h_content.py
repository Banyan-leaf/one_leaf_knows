from gmssl import sm3
from typing import List

def compute_h_content(core_text: str, subject_tags: List[str]) -> str:
    # 略过噪点过滤，直接哈希原文
    msg_bytes = core_text.encode('utf-8')
    msg_list = list(msg_bytes)
    hash_hex = sm3.sm3_hash(msg_list)
    return hash_hex