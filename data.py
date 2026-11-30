"""
data.py  -  Input datasets.

* sample_city() / sample_parcels()  : small hand-made dataset for the demo, so
                                      every result can be checked by hand.
* random_city() / random_parcels()  : seeded random data of any size, used for
                                      the performance tests in Phase 4.
"""

import math
import random

from graph import Graph
from models import Parcel

DEPOT = "Depot"


def sample_city():
    """A 12-node road map. Distances are in km."""
    g = Graph()
    roads = [
        ("Depot", "Station", 2), ("Depot", "Market", 4), ("Depot", "Hospital", 7),
        ("Station", "School", 4), ("Station", "Library", 6),
        ("Market", "Mall", 3), ("Market", "School", 2),
        ("Hospital", "Park", 3), ("Hospital", "Library", 4),
        ("School", "Park", 5), ("Mall", "Stadium", 4), ("Mall", "Airport", 9),
        ("Park", "Temple", 2), ("Library", "College", 3),
        ("Stadium", "Airport", 5), ("Stadium", "Temple", 6),
        ("Temple", "College", 5),
    ]
    for u, v, w in roads:
        g.add_edge(u, v, w)
    return g


def sample_parcels():
    """14 parcels: (id, destination, weight kg, deadline h, priority 1-5)."""
    rows = [
        (1, "Market", 8, 3, 5), (2, "Mall", 12, 6, 3), (3, "Hospital", 5, 2, 5),
        (4, "School", 9, 8, 2), (5, "Park", 15, 12, 4), (6, "Airport", 10, 5, 4),
        (7, "Library", 7, 10, 3), (8, "Stadium", 14, 24, 1), (9, "Temple", 6, 9, 2),
        (10, "College", 11, 4, 4), (11, "Station", 4, 2, 5), (12, "Market", 6, 15, 2),
        (13, "Mall", 13, 18, 1), (14, "Hospital", 8, 7, 3),
    ]
    return [Parcel(*r) for r in rows]


def random_city(n_nodes, seed=1):
    """Random connected road network with n_nodes junctions (node 0 = Depot).

    Junctions get random (x, y) positions. Each new junction is joined to its
    nearest earlier junction (this guarantees the graph is connected), then
    every junction is also joined to its 2 nearest neighbours so that there
    are alternative routes, like in a real city.
    """
    rnd = random.Random(seed)
    names = [DEPOT] + [f"N{i}" for i in range(1, n_nodes)]
    pos = {n: (rnd.uniform(0, 100), rnd.uniform(0, 100)) for n in names}

    def road_len(a, b):                          # straight line x a bendy-road factor
        return round(math.dist(pos[a], pos[b]) * rnd.uniform(1.0, 1.3) + 0.1, 2)

    g = Graph()
    for i in range(1, n_nodes):
        nearest = min(names[:i], key=lambda o: math.dist(pos[names[i]], pos[o]))
        g.add_edge(names[i], nearest, road_len(names[i], nearest))
    for a in names:
        others = sorted((o for o in names if o != a),
                        key=lambda o: math.dist(pos[a], pos[o]))[:2]
        for b in others:
            if b not in g.adj[a]:
                g.add_edge(a, b, road_len(a, b))
    return g


def random_parcels(n_parcels, node_names, seed=1):
    """Random parcels addressed to random non-depot nodes."""
    rnd = random.Random(seed)
    targets = [n for n in node_names if n != DEPOT]
    return [Parcel(pid=i + 1,
                   destination=rnd.choice(targets),
                   weight=rnd.randint(1, 20),
                   deadline=rnd.randint(1, 24),
                   priority=rnd.randint(1, 5))
            for i in range(n_parcels)]
