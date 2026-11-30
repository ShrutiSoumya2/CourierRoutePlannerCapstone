"""
main.py  -  Run this file to see the whole Smart Courier Planner working.

    python main.py

It prints an output trace for every phase of the capstone:
    Phase 1  problem setup (parcels + road graph)
    Phase 2  sorting + knapsack DP (packing plan)
    Phase 3  Dijkstra + nearest-neighbour route
Phase 4 (performance) is in benchmark.py, tests are in tests.py.
"""

from data import DEPOT, sample_city, sample_parcels
from knapsack import knapsack_bruteforce, knapsack_greedy
from planner import plan_all_trips, plan_trip
from sorting import merge_sort, parcel_priority_key
from tsp import optimal_bruteforce, tour_length, two_opt

CAPACITY = 45          # van capacity in kg


def line(title):
    print("\n" + "=" * 70)
    print(title)
    print("=" * 70)


def main():
    city = sample_city()
    parcels = sample_parcels()

    # ------------------------------------------------------------ PHASE 1
    line("PHASE 1 - PROBLEM SETUP")
    print(f"Van capacity : {CAPACITY} kg")
    print(f"Road graph   : {len(city.nodes())} locations, {city.edge_count()} roads")
    print("\nRoad network (adjacency list):")
    for node, nbrs in city.adj.items():
        print(f"  {node:<9} -> " + ", ".join(f"{n}({w} km)" for n, w in nbrs.items()))
    print(f"\nParcels waiting at the depot ({len(parcels)}), "
          f"total weight {sum(p.weight for p in parcels)} kg:")
    for p in parcels:
        print("  " + str(p))

    # ------------------------------------------------------------ PHASE 2
    trip = plan_trip(parcels, city, DEPOT, CAPACITY)

    line("PHASE 2 - PARCEL PRIORITISATION (MERGE SORT)")
    print("Parcels sorted by earliest deadline, then highest priority:")
    for p in trip.sorted_parcels:
        print("  " + str(p))

    line("PHASE 2 - BOX FILLING (0/1 KNAPSACK, DYNAMIC PROGRAMMING)")
    print("DP table excerpt: best value for the first i parcels at capacity c")
    cols = list(range(0, CAPACITY + 1, 5))
    print("  parcels\\cap " + "".join(f"{c:>5}" for c in cols))
    for i in range(0, len(trip.sorted_parcels) + 1):
        label = "none" if i == 0 else f"P{trip.sorted_parcels[i - 1].pid}"
        print(f"  {label:>10}  " + "".join(f"{trip.dp_table[i][c]:>5}" for c in cols))

    print(f"\nOptimal value for trip 1 : {trip.total_value}")
    print(f"Weight loaded            : {trip.total_weight} / {CAPACITY} kg")
    print("Selected parcels:")
    for p in trip.chosen:
        print("  " + str(p))
    print("Left for the next trip   : " + ", ".join(f"P{p.pid}" for p in trip.remaining))

    greedy_value, _ = knapsack_greedy(parcels, CAPACITY)
    brute_value, _ = knapsack_bruteforce(parcels, CAPACITY)
    print(f"\nCheck: greedy value = {greedy_value}, DP value = {trip.total_value}, "
          f"brute-force (all 2^{len(parcels)} subsets) = {brute_value}")

    # ------------------------------------------------------------ PHASE 3
    line("PHASE 3 - ROUTE MAKER (DIJKSTRA + NEAREST-NEIGHBOUR TSP)")
    print("Delivery stops for trip 1:", ", ".join(trip.stops))
    nodes = [DEPOT] + trip.stops
    print("\nShortest road distance between stops (km, from Dijkstra):")
    print("  " + " " * 9 + "".join(f"{n[:8]:>9}" for n in nodes))
    for a in nodes:
        print(f"  {a:<9}" + "".join(f"{trip.dist_table[a][b]:>9.0f}" for b in nodes))

    print("\nFinal visiting order (nearest neighbour):")
    print("  " + " -> ".join(trip.tour))
    print("\nLeg-by-leg distance (shortest road distance from Dijkstra):")
    for a, b in zip(trip.tour, trip.tour[1:]):
        print(f"  {a:<9} -> {b:<9} {trip.dist_table[a][b]:>4.0f} km")
    print(f"  {'Total route length':<22} {trip.tour_km:>4.0f} km\n")
    print("Actual roads driven     : " + " -> ".join(trip.road_path))
    print("Loading order (load first -> load last):")
    print("  " + ", ".join(f"P{p.pid}({p.destination})" for p in trip.load_order))

    improved = two_opt(trip.tour, trip.dist_table)
    best_tour, best_len = optimal_bruteforce(nodes, DEPOT, trip.dist_table) \
        if len(nodes) <= 9 else (None, None)
    print(f"\nOptimisation check: nearest-neighbour {trip.tour_km:.1f} km, "
          f"after 2-opt {tour_length(improved, trip.dist_table):.1f} km"
          + (f", true optimum {best_len:.1f} km" if best_len else ""))

    # ------------------------------------------------------------ ALL TRIPS
    line("FULL DAY PLAN - ALL PARCELS DELIVERED IN SEVERAL TRIPS")
    trips, undeliverable = plan_all_trips(parcels, city, DEPOT, CAPACITY)
    total_km = 0.0
    for n, t in enumerate(trips, 1):
        total_km += t.tour_km
        print(f"Trip {n}: parcels {[p.pid for p in t.chosen]}  "
              f"load {t.total_weight}/{CAPACITY} kg  value {t.total_value}  "
              f"distance {t.tour_km:.1f} km")
        print("        route: " + " -> ".join(t.tour))
    print(f"\nTrips needed: {len(trips)}   Total distance: {total_km:.1f} km")
    if undeliverable:
        print("Too heavy for the van:", [p.pid for p in undeliverable])


if __name__ == "__main__":
    main()
