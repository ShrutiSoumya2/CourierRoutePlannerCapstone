"""
tests.py  -  Correctness tests (Phase 4 evidence).

    python tests.py

Each test checks one algorithm against a trusted answer (Python's own sorted(),
brute force, or a result worked out by hand).
"""

import random
import unittest

from data import DEPOT, random_city, random_parcels, sample_city, sample_parcels
from graph import Graph, reconstruct_path
from knapsack import knapsack_bruteforce, knapsack_dp
from models import Parcel
from planner import plan_all_trips, plan_trip
from sorting import merge_sort, parcel_priority_key, quick_sort
from tsp import (build_distance_table, nearest_neighbor, optimal_bruteforce,
                 tour_length, two_opt)


class TestSorting(unittest.TestCase):
    def test_merge_sort_matches_python_sorted(self):
        rnd = random.Random(1)
        for n in [0, 1, 2, 10, 500]:
            data = [rnd.randint(0, 100) for _ in range(n)]
            self.assertEqual(merge_sort(data), sorted(data))

    def test_quick_sort_matches_python_sorted(self):
        rnd = random.Random(2)
        data = [rnd.randint(0, 20) for _ in range(500)]       # many duplicates
        self.assertEqual(quick_sort(data), sorted(data))

    def test_merge_sort_is_stable(self):
        pairs = [(1, "a"), (0, "b"), (1, "c"), (0, "d")]
        self.assertEqual(merge_sort(pairs, key=lambda x: x[0]),
                         [(0, "b"), (0, "d"), (1, "a"), (1, "c")])

    def test_parcel_order_deadline_then_priority(self):
        a = Parcel(1, "X", 5, deadline=4, priority=2)
        b = Parcel(2, "X", 5, deadline=4, priority=5)
        c = Parcel(3, "X", 5, deadline=1, priority=1)
        order = [p.pid for p in merge_sort([a, b, c], parcel_priority_key)]
        self.assertEqual(order, [3, 2, 1])


class TestKnapsack(unittest.TestCase):
    def test_dp_equals_bruteforce_on_random_inputs(self):
        for seed in range(40):
            p = random_parcels(10, ["Depot", "A", "B", "C"], seed)
            cap = random.Random(seed).randint(10, 60)
            self.assertEqual(knapsack_dp(p, cap)[0], knapsack_bruteforce(p, cap)[0])

    def test_never_exceeds_capacity_and_value_matches(self):
        p = sample_parcels()
        value, chosen, _ = knapsack_dp(p, 45)
        self.assertLessEqual(sum(x.weight for x in chosen), 45)
        self.assertEqual(sum(x.value for x in chosen), value)

    def test_hand_worked_example(self):
        # weights 1,3,4,5 values (priority*10 + 24 - deadline) chosen for easy maths
        items = [Parcel(1, "X", 1, 24, 1), Parcel(2, "X", 3, 24, 4),
                 Parcel(3, "X", 4, 24, 5), Parcel(4, "X", 5, 24, 7)]
        # values: 10, 40, 50, 70.  Capacity 7 -> best is weights 3+4 = 90? vs 5+1 = 80
        value, chosen, _ = knapsack_dp(items, 7)
        self.assertEqual(value, 90)
        self.assertEqual(sorted(x.pid for x in chosen), [2, 3])

    def test_nothing_fits(self):
        value, chosen, _ = knapsack_dp([Parcel(1, "X", 50, 5, 5)], 10)
        self.assertEqual((value, chosen), (0, []))


class TestDijkstra(unittest.TestCase):
    def test_known_distances_in_sample_city(self):
        dist, prev = sample_city().dijkstra("Depot")
        self.assertEqual(dist["Station"], 2)
        self.assertEqual(dist["School"], 6)          # Depot-Market-School = 4+2
        self.assertEqual(dist["Airport"], 16)        # Depot-Market-Mall-Airport
        self.assertEqual(reconstruct_path(prev, "Depot", "Airport"),
                         ["Depot", "Market", "Mall", "Airport"])

    def test_shortcut_beats_direct_road(self):
        g = Graph()
        g.add_edge("A", "B", 10)
        g.add_edge("A", "C", 3)
        g.add_edge("C", "B", 3)
        self.assertEqual(g.dijkstra("A")[0]["B"], 6)

    def test_matches_floyd_warshall_on_random_graph(self):
        g = random_city(30, seed=4)
        nodes = g.nodes()
        d = {u: {v: (0 if u == v else g.adj[u].get(v, float("inf"))) for v in nodes}
             for u in nodes}
        for k in nodes:                               # independent algorithm
            for i in nodes:
                for j in nodes:
                    d[i][j] = min(d[i][j], d[i][k] + d[k][j])
        for source in nodes[:5]:
            dist, _ = g.dijkstra(source)
            for v in nodes:
                self.assertAlmostEqual(dist[v], d[source][v], places=6)

    def test_unreachable_node(self):
        g = Graph()
        g.add_edge("A", "B", 1)
        g.adj["Z"] = {}
        dist, prev = g.dijkstra("A")
        self.assertEqual(dist["Z"], float("inf"))
        self.assertEqual(reconstruct_path(prev, "A", "Z"), [])


class TestRoute(unittest.TestCase):
    def setUp(self):
        self.city = random_city(40, seed=9)
        rnd = random.Random(9)
        self.stops = [DEPOT] + rnd.sample([n for n in self.city.nodes() if n != DEPOT], 7)
        self.dist, _ = build_distance_table(self.city, self.stops)

    def test_nearest_neighbour_is_valid_closed_tour(self):
        tour = nearest_neighbor(self.stops, DEPOT, self.dist)
        self.assertEqual(tour[0], DEPOT)
        self.assertEqual(tour[-1], DEPOT)
        self.assertEqual(sorted(tour[:-1]), sorted(self.stops))   # each stop once

    def test_heuristics_never_beat_optimum_and_2opt_never_worse(self):
        nn = nearest_neighbor(self.stops, DEPOT, self.dist)
        improved = two_opt(nn, self.dist)
        _, best = optimal_bruteforce(self.stops, DEPOT, self.dist)
        self.assertLessEqual(best, tour_length(improved, self.dist) + 1e-9)
        self.assertLessEqual(tour_length(improved, self.dist),
                             tour_length(nn, self.dist) + 1e-9)


class TestPlanner(unittest.TestCase):
    def test_every_parcel_delivered_exactly_once(self):
        parcels = sample_parcels()
        trips, bad = plan_all_trips(parcels, sample_city(), DEPOT, 45)
        delivered = sorted(p.pid for t in trips for p in t.chosen)
        self.assertEqual(delivered, sorted(p.pid for p in parcels))
        self.assertEqual(bad, [])
        for t in trips:
            self.assertLessEqual(t.total_weight, 45)

    def test_overweight_parcel_reported_not_looped_forever(self):
        parcels = [Parcel(1, "Market", 10, 3, 5), Parcel(2, "Mall", 99, 3, 5)]
        trips, bad = plan_all_trips(parcels, sample_city(), DEPOT, 45)
        self.assertEqual([p.pid for p in bad], [2])
        self.assertEqual(len(trips), 1)

    def test_route_starts_and_ends_at_depot(self):
        trip = plan_trip(sample_parcels(), sample_city(), DEPOT, 45)
        self.assertEqual(trip.tour[0], DEPOT)
        self.assertEqual(trip.tour[-1], DEPOT)
        self.assertEqual(trip.road_path[0], DEPOT)
        self.assertEqual(trip.road_path[-1], DEPOT)


if __name__ == "__main__":
    unittest.main(verbosity=2)
