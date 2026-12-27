import requests, json

url = 'http://127.0.0.1:8000/api/v2/entity/encode'
payload = {
    "subject_tags": ["1201020", "1202030"],
    "core_text": "一种基于图神经网络的知识推理方法",
    "graph_edges": [["n1", "n2"], ["n2", "n3"]],
    "node_id": "n1"
}
r = requests.post(url, json=payload)
print(r.status_code)
print(json.dumps(r.json(), indent=2, ensure_ascii=False))