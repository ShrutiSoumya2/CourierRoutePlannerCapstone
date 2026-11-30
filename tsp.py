"""
tsp.py  -  Route planning (Travelling Salesman Problem) for the courier.

The courier must start at the depot, visit every delivery stop once, and come
back. TSP is NP-hard, so an exact answer is only practical for a handful of
stops. We therefore use an APPROXIMATION:

1. nearest_neighbor  - always drive to the closest unvisited stop. O(k^2).
2. two_opt           - OPTIONAL improvement: repeatedly reverse a section of the
                       route if that makes it shorter. Used in Phase 4 as the
                       suggested optimisation.
3. optimal_bruteforce- tries every order (k!). Only for tiny k, to measure how
                       close the heuristics get to the true best route.

All of them use a distance table `dist[a][b]` = shortest road distance between
stops a and b, which we build with Dijkstra.
"""

from itertools import permutations

from graph import reconstruct_path


def build_distance_table(graph, stops):
    """Run Dijkstra from every stop; keep distances between stops only.
    Returns (dist_table, prev_table) - prev_table is used to draw real roads."""
    dist_table, prev_table = {}, {}
    for s in stops:
        dist, prev = graph.dijkstra(s)
        dist_table[s] = {t: dist[t] for t in stops}
        prev_table[s] = prev
    return dist_table, prev_table


def nearest_neighbor(stops, start, dist):
    """Greedy tour: go to the closest unvisited stop each time.
    Returns a closed tour like [start, A, B, C, start]."""
    # A LIST (not a set) keeps the order fixed, so ties are always broken the
    # same way (the stop listed first wins) and results are repeatable.
    unvisited = [s for s in stops if s != start]
    tour = [start]
    current = start
    while unvisited:
        nxt = min(unvisited, key=lambda s: dist[current][s])
        tour.append(nxt)
        unvisited.remove(nxt)
        current = nxt
    tour.append(start)                           # return to the depot
    return tour


def tour_length(tour, dist):
    """Total distance of a closed tour."""
    return sum(dist[tour[i]][tour[i + 1]] for i in range(len(tour) - 1))


def two_opt(tour, dist):
    """Improve a tour by reversing segments while it shortens the route."""
    best = list(tour)
    improved = True
    while improved:
        improved = False
        for i in range(1, len(best) - 2):
            for j in range(i + 1, len(best) - 1):
                # Compare the 2 edges we would remove with the 2 we would add
                old = dist[best[i - 1]][best[i]] + dist[best[j]][best[j + 1]]
                new = dist[best[i - 1]][best[j]] + dist[best[i]][best[j + 1]]
                if new < old - 1e-9:
                    best[i:j + 1] = reversed(best[i:j + 1])
                    improved = True
    return best


def optimal_bruteforce(stops, start, dist):
    """Exact best tour by checking all (k-1)! orders. Only for k <= 9 or so."""
    others = [s for s in stops if s != start]
    best_tour, best_len = None, float("inf")
    for perm in permutations(others):
        tour = [start, *perm, start]
        length = tour_length(tour, dist)
        if length < best_len:
            best_tour, best_len = tour, length
    return best_tour, best_len


def expand_to_roads(tour, prev_table):
    """Turn the stop-to-stop tour into the full list of road junctions."""
    full = [tour[0]]
    for a, b in zip(tour, tour[1:]):
        leg = reconstruct_path(prev_table[a], a, b)
        full.extend(leg[1:])                     # skip duplicate first node
    return full
