import heapq
from typing import Dict, List, Optional, Tuple
from models import DeliveryGraph


def dijkstra(graph: DeliveryGraph, start: str) -> Tuple[Dict[str, float], Dict[str, Optional[str]]]:
    
    if start not in graph.adj:
        raise ValueError(f"Start node '{start}' not found in graph.")

    distances: Dict[str, float] = {node: float("inf") for node in graph.nodes()}
    parent: Dict[str, Optional[str]] = {node: None for node in graph.nodes()}
    distances[start] = 0.0

    pq: List[Tuple[float, str]] = [(0.0, start)]

    while pq:
        curr_dist, u = heapq.heappop(pq)
        if curr_dist > distances[u]:
            continue

        for v, weight in graph.adj[u]:
            new_dist = curr_dist + weight
            if new_dist < distances[v]:
                distances[v] = new_dist
                parent[v] = u
                heapq.heappush(pq, (new_dist, v))

    return distances, parent


def reconstruct_path(parent: Dict[str, Optional[str]], start: str, target: str) -> List[str]:
    
    if start == target:
        return [start]
    path: List[str] = []
    curr: Optional[str] = target
    while curr is not None:
        path.append(curr)
        if curr == start:
            path.reverse()
            return path
        curr = parent.get(curr)
    return []  


def nearest_neighbor_tsp(
    graph: DeliveryGraph,
    depot: str,
    stops: List[str],
) -> Tuple[List[str], float, List[List[str]]]:
    
    targets = list(dict.fromkeys(s for s in stops if s != depot))
    cache: Dict[str, Tuple[Dict[str, float], Dict[str, Optional[str]]]] = {}

    def get_shortest(src: str) -> Tuple[Dict[str, float], Dict[str, Optional[str]]]:
        if src not in cache:
            cache[src] = dijkstra(graph, src)
        return cache[src]

    current = depot
    unvisited = set(targets)
    stop_order = [depot]
    expanded_paths: List[List[str]] = []
    total_distance = 0.0

    while unvisited:
        dist_map, parent_map = get_shortest(current)
       
        next_stop = min(unvisited, key=lambda node: dist_map.get(node, float("inf")))
        leg_dist = dist_map.get(next_stop, float("inf"))
        if leg_dist == float("inf"):
            raise RuntimeError(f"No path from '{current}' to unvisited stop '{next_stop}'.")

        leg_path = reconstruct_path(parent_map, current, next_stop)
        expanded_paths.append(leg_path)
        total_distance += leg_dist
        stop_order.append(next_stop)
        unvisited.remove(next_stop)
        current = next_stop

    
    dist_map, parent_map = get_shortest(current)
    return_dist = dist_map.get(depot, float("inf"))
    if return_dist == float("inf"):
        raise RuntimeError(f"No return path from '{current}' back to depot '{depot}'.")

    expanded_paths.append(reconstruct_path(parent_map, current, depot))
    total_distance += return_dist
    stop_order.append(depot)

    return stop_order, total_distance, expanded_paths