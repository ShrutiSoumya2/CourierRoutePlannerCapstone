"""
graph.py  -  Road network (weighted undirected graph) and Dijkstra's algorithm.

Graph format: ADJACENCY LIST, a dictionary  node -> {neighbour: distance_km}
    {"Depot": {"Station": 2, "Market": 4}, "Station": {"Depot": 2, ...}, ...}

Why an adjacency list? Road maps are sparse (few roads per junction), so it
uses O(V + E) memory instead of O(V^2) for an adjacency matrix.

Dijkstra's algorithm finds the shortest distance from ONE source node to every
other node (all edge weights must be >= 0). With a binary heap (heapq):
    Time O((V + E) log V)
"""

import heapq


class Graph:
    def __init__(self):
        self.adj = {}

    def add_edge(self, u, v, w):
        """Add an undirected road of length w km between u and v."""
        self.adj.setdefault(u, {})[v] = w
        self.adj.setdefault(v, {})[u] = w

    def nodes(self):
        return list(self.adj)

    def edge_count(self):
        return sum(len(nbrs) for nbrs in self.adj.values()) // 2

    def dijkstra(self, source):
        """Return (dist, prev).
        dist[x] = shortest distance source -> x
        prev[x] = the node just before x on that shortest path
        """
        dist = {node: float("inf") for node in self.adj}
        prev = {node: None for node in self.adj}
        dist[source] = 0
        heap = [(0, source)]                     # priority queue of (distance, node)

        while heap:
            d, u = heapq.heappop(heap)           # closest unfinished node
            if d > dist[u]:                      # stale entry -> skip
                continue
            for v, w in self.adj[u].items():     # relax every outgoing road
                new_d = d + w
                if new_d < dist[v]:
                    dist[v] = new_d
                    prev[v] = u
                    heapq.heappush(heap, (new_d, v))
        return dist, prev


def reconstruct_path(prev, source, target):
    """Follow the 'prev' links backwards from target to source."""
    path = []
    node = target
    while node is not None:
        path.append(node)
        node = prev[node]
    path.reverse()
    if path[0] != source:                        # target was unreachable
        return []
    return path
