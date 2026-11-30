"""
planner.py  -  The courier planning pipeline that joins all four techniques.

    parcels ──► [1] MERGE SORT        order by deadline / priority
            ──► [2] KNAPSACK DP       pick the best set that fits the van
            ──► [3] DIJKSTRA          shortest road distance between stops
            ──► [4] NEAREST NEIGHBOUR visiting order (TSP approximation)
            ──► loading order (sort again: last stop is loaded first)
"""

from dataclasses import dataclass, field

from knapsack import knapsack_dp
from sorting import merge_sort, parcel_priority_key
from tsp import (build_distance_table, expand_to_roads, nearest_neighbor,
                 tour_length)


@dataclass
class TripPlan:
    sorted_parcels: list
    chosen: list
    remaining: list
    total_weight: int
    total_value: int
    stops: list
    tour: list
    tour_km: float
    road_path: list
    load_order: list
    dp_table: list = field(repr=False, default_factory=list)
    dist_table: dict = field(repr=False, default_factory=dict)


def plan_trip(parcels, graph, depot, capacity):
    """Plan ONE trip for the given parcels. Returns a TripPlan."""
    # Step 1 - sort parcels (most urgent first)
    ordered = merge_sort(parcels, key=parcel_priority_key)

    # Step 2 - knapsack DP chooses the most valuable set that fits
    total_value, chosen, table = knapsack_dp(ordered, capacity)
    chosen_ids = {p.pid for p in chosen}
    remaining = [p for p in ordered if p.pid not in chosen_ids]

    if not chosen:                               # nothing fits at all
        return TripPlan(ordered, [], remaining, 0, 0, [], [depot], 0.0,
                        [depot], [], table, {})

    # Step 3 - Dijkstra from the depot and every stop -> distance table
    stops = sorted({p.destination for p in chosen})
    dist, prev = build_distance_table(graph, [depot] + stops)

    # Step 4 - nearest-neighbour TSP gives the visiting order
    tour = nearest_neighbor([depot] + stops, depot, dist)
    km = tour_length(tour, dist)
    road_path = expand_to_roads(tour, prev)

    # Loading order: the LAST stop must be loaded FIRST (so the first stop's
    # parcels are on top). We reuse merge sort, keyed by position in the tour.
    position = {stop: i for i, stop in enumerate(tour[1:-1])}
    load_order = merge_sort(chosen, key=lambda p: -position[p.destination])

    return TripPlan(ordered, chosen, remaining,
                    sum(p.weight for p in chosen), total_value, stops, tour,
                    km, road_path, load_order, table, dist)


def plan_all_trips(parcels, graph, depot, capacity):
    """Keep planning trips until every deliverable parcel has been assigned.
    Parcels heavier than the van can never be delivered; they are returned
    separately."""
    undeliverable = [p for p in parcels if p.weight > capacity]
    pending = [p for p in parcels if p.weight <= capacity]
    trips = []
    while pending:
        trip = plan_trip(pending, graph, depot, capacity)
        trips.append(trip)
        pending = trip.remaining
    return trips, undeliverable
