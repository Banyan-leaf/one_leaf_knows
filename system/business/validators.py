import json
import os

def _get_node_code(node):
    """尝试从节点中提取编码，兼容不同层级字段名"""
    for field in ('code', 'level_2_code', 'level_1_code'):
        if field in node:
            return str(node[field])
    return None

def _extract_codes(obj, codes_set):
    """递归提取所有叶子节点的编码，叶子节点定义为没有 children 字段的节点"""
    if isinstance(obj, dict):
        # 检查是否为叶子节点
        if 'children' not in obj or not obj['children']:
            code = _get_node_code(obj)
            if code:
                codes_set.add(code)
        else:
            # 有子节点，继续递归
            for child in obj['children']:
                _extract_codes(child, codes_set)
    elif isinstance(obj, list):
        for item in obj:
            _extract_codes(item, codes_set)

def load_valid_codes():
    path = os.path.join(os.path.dirname(__file__), '../../knowledge/gb_t13745_2009.json')
    try:
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        valid_set = set()
        _extract_codes(data, valid_set)
        return valid_set if valid_set else None
    except FileNotFoundError:
        return None

def validate_subject_tags(tags):
    valid_set = load_valid_codes()
    if valid_set is None:
        print("[验证] gb_t13745_2009.json 未找到或格式错误，跳过验证")
        return True, ""
    if not valid_set:
        print("[验证] 未提取到有效叶子代码，跳过验证")
        return True, ""
    invalid = [t for t in tags if t not in valid_set]
    if invalid:
        return False, f"无效的学科标签: {', '.join(invalid)}"
    return True, ""