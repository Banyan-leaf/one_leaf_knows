from abc import ABC, abstractmethod
from typing import List, Tuple, Optional

class IEncoder(ABC):
    @abstractmethod
    def encode(self, subject_tags: List[str], core_text: str,
               graph_edges: List[Tuple[str, str]], node_id: str) -> dict:
        """返回包含 uuid, g_sub, g_net 的字典"""
        pass