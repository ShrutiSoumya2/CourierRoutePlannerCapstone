from dataclasses import dataclass
from typing import Dict, List, Tuple


@dataclass(frozen=True)
class Parcel:
    
    parcel_id: str
    destination: str
    weight: int       
    priority: int     
    deadline: int     


class DeliveryGraph:
    

    def __init__(self, directed: bool = False) -> None:
        self.directed = directed
        self.adj: Dict[str, List[Tuple[str, float]]] = {}

    def add_node(self, node: str) -> None:
        if node not in self.adj:
            self.adj[node] = []

    def add_edge(self, u: str, v: str, weight: float) -> None:
        if weight < 0:
            raise ValueError("Edge weights must be non-negative for Dijkstra's algorithm.")
        self.add_node(u)
        self.add_node(v)
        self.adj[u].append((v, weight))
        if not self.directed:
            self.adj[v].append((u, weight))

    def nodes(self) -> List[str]:
        return list(self.adj.keys())