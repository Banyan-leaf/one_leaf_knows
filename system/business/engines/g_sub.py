from gmssl import sm3
from typing import List

def compute_g_sub(subject_tags: List[str]) -> str:
    unique_sorted = sorted(list(set(subject_tags)))
    combined_str = "".join(unique_sorted)
    msg_bytes = combined_str.encode('utf-8')
    msg_list = list(msg_bytes)               # 转为整数列表
    hash_hex = sm3.sm3_hash(msg_list)        # 返回64字符十六进制
    return hash_hex