from models import DeliveryGraph, Parcel
from packing import knapsack_pack_parcels, sort_parcels
from routing import dijkstra, nearest_neighbor_tsp, reconstruct_path


def build_sample_scenario():
    parcels = [
        Parcel("PKG-1", "HUB_NORTH", weight=4, priority=90, deadline=2),
        Parcel("PKG-2", "HUB_EAST", weight=7, priority=95, deadline=4),
        Parcel("PKG-3", "HUB_SOUTH", weight=5, priority=70, deadline=1),
        Parcel("PKG-4", "HUB_WEST", weight=3, priority=50, deadline=6),
        Parcel("PKG-5", "HUB_NORTH", weight=6, priority=80, deadline=3),
    ]
    vehicle_capacity = 14

    graph = DeliveryGraph(directed=False)
    roads = [
        ("DEPOT", "HUB_NORTH", 4.0),
        ("DEPOT", "HUB_SOUTH", 6.0),
        ("HUB_NORTH", "HUB_EAST", 5.0),
        ("HUB_SOUTH", "HUB_EAST", 4.0),
        ("HUB_SOUTH", "HUB_WEST", 7.0),
        ("HUB_EAST", "HUB_WEST", 6.0),
        ("HUB_NORTH", "HUB_WEST", 9.0),
    ]
    for u, v, dist in roads:
        graph.add_edge(u, v, dist)

    return parcels, vehicle_capacity, graph


def main() -> None:
    parcels, capacity, graph = build_sample_scenario()
    depot = "DEPOT"

    print("=== PHASE 2: SORTING & 0/1 KNAPSACK PACKING PLAN ===")
    prioritized = sort_parcels(parcels)
    print("Prioritized parcels (by priority desc, deadline asc):")
    for p in prioritized:
        print(f"  - {p.parcel_id} -> {p.destination} | wt={p.weight}, prio={p.priority}, deadline={p.deadline}")

    total_prio, total_wt, packed_parcels = knapsack_pack_parcels(prioritized, capacity)
    print(f"\nVehicle Weight Capacity: {capacity}")
    print(f"Selected Parcels ({len(packed_parcels)}): {[p.parcel_id for p in packed_parcels]}")
    print(f"Packed Weight: {total_wt}/{capacity} | Total Priority Score: {total_prio}")

    print("\n=== PHASE 3: DIJKSTRA SHORTEST PATHS & NEAREST-NEIGHBOR TSP ===")
    distances, parents = dijkstra(graph, depot)
    print(f"Shortest distances from {depot}:")
    for node, dist in sorted(distances.items()):
        path = " -> ".join(reconstruct_path(parents, depot, node))
        print(f"  - {depot} to {node}: {dist:.1f} km ({path})")

    target_stops = [p.destination for p in packed_parcels]
    route_stops, total_dist, legs = nearest_neighbor_tsp(graph, depot, target_stops)
    print(f"\nNearest-Neighbor Delivery Tour: {' -> '.join(route_stops)}")
    print(f"Total Tour Distance: {total_dist:.1f} km")
    for idx, leg in enumerate(legs, start=1):
        print(f"  Leg {idx}: {' -> '.join(leg)}")


if __name__ == "__main__":
    main()