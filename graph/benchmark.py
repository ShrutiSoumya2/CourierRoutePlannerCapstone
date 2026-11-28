import random
import time
from typing import List
from models import DeliveryGraph, Parcel
from packing import knapsack_pack_parcels, sort_parcels
from routing import dijkstra, nearest_neighbor_tsp


def generate_synthetic_data(num_parcels: int, num_nodes: int, seed: int = 42):
    
    rng = random.Random(seed)
    nodes = ["DEPOT"] + [f"N{i}" for i in range(1, num_nodes)]

    parcels: List[Parcel] = []
    for i in range(1, num_parcels + 1):
        parcels.append(
            Parcel(
                parcel_id=f"P{i:03d}",
                destination=rng.choice(nodes[1:]),
                weight=rng.randint(1, 10),
                priority=rng.randint(1, 100),
                deadline=rng.randint(1, 24),
            )
        )

    graph = DeliveryGraph(directed=False)
    for node in nodes:
        graph.add_node(node)

    # Ensure connectivity via spanning backbone
    for i in range(1, len(nodes)):
        graph.add_edge(nodes[i - 1], nodes[i], float(rng.randint(2, 15)))

    # Add extra random roads
    extra_edges = num_nodes * 2
    for _ in range(extra_edges):
        u, v = rng.sample(nodes, 2)
        graph.add_edge(u, v, float(rng.randint(2, 20)))

    return parcels, graph, nodes[1:]


def run_benchmarks(sizes: List[tuple[int, int]] = [(10, 8), (30, 15), (60, 25), (100, 40)]) -> None:
    print(f"{'Parcels':>7} | {'Nodes':>5} | {'Sort (ms)':>9} | {'DP (ms)':>8} | {'Dijkstra (ms)':>13} | {'TSP NN (ms)':>11}")
    print("-" * 76)

    for num_parcels, num_nodes in sizes:
        parcels, graph, stops = generate_synthetic_data(num_parcels, num_nodes)
        capacity = max(10, sum(p.weight for p in parcels) // 2)

        t0 = time.perf_counter()
        sorted_p = sort_parcels(parcels)
        t_sort = (time.perf_counter() - t0) * 1000

        t0 = time.perf_counter()
        _, _, packed = knapsack_pack_parcels(sorted_p, capacity)
        t_dp = (time.perf_counter() - t0) * 1000

        t0 = time.perf_counter()
        dijkstra(graph, "DEPOT")
        t_dijk = (time.perf_counter() - t0) * 1000

        packed_stops = [p.destination for p in packed] or stops[: min(5, len(stops))]
        t0 = time.perf_counter()
        nearest_neighbor_tsp(graph, "DEPOT", packed_stops)
        t_tsp = (time.perf_counter() - t0) * 1000

        print(f"{num_parcels:>7} | {num_nodes:>5} | {t_sort:>9.3f} | {t_dp:>8.3f} | {t_dijk:>13.3f} | {t_tsp:>11.3f}")


if __name__ == "__main__":
    run_benchmarks()