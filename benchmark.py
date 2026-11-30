"""
benchmark.py  -  Phase 4: performance testing and optimisation evidence.

    python benchmark.py

It measures the runtime of every major step on small AND large inputs, checks
how good the approximation (nearest neighbour) is compared with the true best
route, and saves:
    results.json            all measured numbers
    charts/*.png            runtime charts used in the report
"""

import gc
import json
import os
import random
import time

import matplotlib
matplotlib.use("Agg")                            # draw charts without a window
import matplotlib.pyplot as plt

from data import DEPOT, random_city, random_parcels
from knapsack import knapsack_bruteforce, knapsack_dp, knapsack_greedy
from sorting import merge_sort, parcel_priority_key, quick_sort
from tsp import (build_distance_table, nearest_neighbor, optimal_bruteforce,
                 tour_length, two_opt)

os.makedirs("charts", exist_ok=True)
RESULTS = {}


def timed(fn, repeat=3):
    """Run fn() a few times and return the BEST time in milliseconds."""
    best = float("inf")
    for _ in range(repeat):
        gc.collect()                             # reduce timing noise
        start = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - start)
    return best * 1000


def names(n):
    return [DEPOT] + [f"N{i}" for i in range(1, n)]


def save_chart(filename, title, xlabel, series, logy=False, logx=False):
    """series = {label: (xs, ys)}"""
    plt.figure(figsize=(7, 4.2))
    for label, (xs, ys) in series.items():
        plt.plot(xs, ys, marker="o", linewidth=2, label=label)
    plt.title(title, fontsize=12, fontweight="bold")
    plt.xlabel(xlabel)
    plt.ylabel("Runtime (milliseconds)")
    if logy:
        plt.yscale("log")
    if logx:
        plt.xscale("log")
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(f"charts/{filename}", dpi=150)
    plt.close()


# --------------------------------------------------------------- 1. SORTING
def bench_sorting():
    sizes = [1000, 2000, 5000, 10000, 20000, 40000]
    merge_t, quick_t, builtin_t = [], [], []
    for n in sizes:
        data = random_parcels(n, names(60), seed=n)
        merge_t.append(timed(lambda: merge_sort(data, parcel_priority_key)))
        quick_t.append(timed(lambda: quick_sort(data, parcel_priority_key)))
        builtin_t.append(timed(lambda: sorted(data, key=parcel_priority_key)))
    RESULTS["sorting"] = {"sizes": sizes, "merge_sort_ms": merge_t,
                          "quick_sort_ms": quick_t, "python_sorted_ms": builtin_t}
    save_chart("1_sorting.png", "Sorting parcels: runtime vs number of parcels",
               "Number of parcels (n)",
               {"Merge sort": (sizes, merge_t), "Quick sort": (sizes, quick_t),
                "Python built-in sorted()": (sizes, builtin_t)})


# -------------------------------------------------------------- 2. KNAPSACK
def bench_knapsack():
    cap = 200
    sizes = [100, 200, 400, 800, 1600]
    t_n = [timed(lambda p=random_parcels(n, names(60), n): knapsack_dp(p, cap), 2)
           for n in sizes]

    n_fixed = 400
    caps = [100, 200, 400, 800, 1600]
    parcels = random_parcels(n_fixed, names(60), 7)
    t_c = [timed(lambda c=c: knapsack_dp(parcels, c), 2) for c in caps]

    bf_sizes = [8, 10, 12, 14, 16, 18, 20]
    t_dp_small, t_bf = [], []
    for n in bf_sizes:
        p = random_parcels(n, names(60), n)
        t_dp_small.append(timed(lambda: knapsack_dp(p, 60), 3))
        t_bf.append(timed(lambda: knapsack_bruteforce(p, 60), 3))

    RESULTS["knapsack"] = {
        "capacity_fixed": cap, "n_sizes": sizes, "dp_vs_n_ms": t_n,
        "n_fixed": n_fixed, "capacities": caps, "dp_vs_capacity_ms": t_c,
        "bf_sizes": bf_sizes, "dp_small_ms": t_dp_small, "bruteforce_ms": t_bf}

    save_chart("2a_knapsack_vs_n.png",
               f"Knapsack DP: runtime vs parcels (capacity fixed at {cap} kg)",
               "Number of parcels (n)", {"DP": (sizes, t_n)})
    save_chart("2b_knapsack_vs_capacity.png",
               f"Knapsack DP: runtime vs van capacity (n fixed at {n_fixed})",
               "Van capacity (kg)", {"DP": (caps, t_c)})
    save_chart("2c_dp_vs_bruteforce.png",
               "Dynamic programming vs brute force (log scale)",
               "Number of parcels (n)",
               {"Dynamic programming": (bf_sizes, t_dp_small),
                "Brute force (all subsets)": (bf_sizes, t_bf)}, logy=True)


# -------------------------------------------------------------- 3. DIJKSTRA
def bench_dijkstra():
    sizes = [100, 200, 400, 800, 1200, 1600]
    times, edges = [], []
    for v in sizes:
        g = random_city(v, seed=3)
        edges.append(g.edge_count())
        times.append(timed(lambda: g.dijkstra(DEPOT), 5))
    RESULTS["dijkstra"] = {"nodes": sizes, "edges": edges, "ms": times}
    save_chart("3_dijkstra.png",
               "Dijkstra (one source): runtime vs number of locations",
               "Number of locations (V)", {"Dijkstra (heap)": (sizes, times)})


# ------------------------------------------------------------------ 4. TSP
def bench_tsp():
    city = random_city(1600, seed=5)
    all_nodes = [n for n in city.nodes() if n != DEPOT]
    random.Random(5).shuffle(all_nodes)

    sizes = [25, 50, 100, 200, 400, 800]
    t_table, t_nn, t_2opt = [], [], []
    two_opt_sizes = []
    for k in sizes:
        stops = [DEPOT] + all_nodes[:k]
        t_table.append(timed(lambda: build_distance_table(city, stops), 1))
        dist, _ = build_distance_table(city, stops)
        t_nn.append(timed(lambda: nearest_neighbor(stops, DEPOT, dist), 3))
        if k <= 200:                              # 2-opt is slow in pure Python
            tour = nearest_neighbor(stops, DEPOT, dist)
            t_2opt.append(timed(lambda: two_opt(tour, dist), 1))
            two_opt_sizes.append(k)
    RESULTS["tsp"] = {"stops": sizes, "dijkstra_table_ms": t_table,
                      "nearest_neighbor_ms": t_nn,
                      "two_opt_stops": two_opt_sizes, "two_opt_ms": t_2opt}
    save_chart("4_route_planning.png",
               "Route planning: runtime vs number of delivery stops",
               "Number of delivery stops (k)",
               {"Distance table (k x Dijkstra)": (sizes, t_table),
                "Nearest neighbour": (sizes, t_nn),
                "2-opt improvement": (two_opt_sizes, t_2opt)}, logy=True)


# ------------------------------------------------- 5. WHOLE-PIPELINE BREAKDOWN
def bench_pipeline():
    city = random_city(400, seed=11)
    cap = 1000                                    # a large delivery truck
    sizes = [50, 100, 200, 400, 800, 1600]
    rows = {"sort": [], "knapsack": [], "dijkstra_table": [], "nearest_neighbor": [],
            "parcels_loaded": [], "stops": []}
    for n in sizes:
        parcels = random_parcels(n, city.nodes(), seed=n)
        rows["sort"].append(timed(lambda: merge_sort(parcels, parcel_priority_key), 2))
        ordered = merge_sort(parcels, parcel_priority_key)
        rows["knapsack"].append(timed(lambda: knapsack_dp(ordered, cap), 1))
        _, chosen, _ = knapsack_dp(ordered, cap)
        stops = [DEPOT] + sorted({p.destination for p in chosen})
        rows["parcels_loaded"].append(len(chosen))
        rows["stops"].append(len(stops) - 1)
        rows["dijkstra_table"].append(timed(lambda: build_distance_table(city, stops), 1))
        dist, _ = build_distance_table(city, stops)
        rows["nearest_neighbor"].append(timed(lambda: nearest_neighbor(stops, DEPOT, dist), 3))
    RESULTS["pipeline"] = {"parcels": sizes, "capacity": cap, **rows}

    plt.figure(figsize=(7.5, 4.4))
    bottom = [0] * len(sizes)
    for key, label in [("sort", "Merge sort"), ("knapsack", "Knapsack DP"),
                       ("dijkstra_table", "Dijkstra distance table"),
                       ("nearest_neighbor", "Nearest-neighbour TSP")]:
        plt.bar([str(s) for s in sizes], rows[key], bottom=bottom, label=label)
        bottom = [b + v for b, v in zip(bottom, rows[key])]
    plt.title("Where does the time go? (full planning pipeline)",
              fontsize=12, fontweight="bold")
    plt.xlabel("Number of parcels at the depot")
    plt.ylabel("Runtime (milliseconds)")
    plt.legend()
    plt.grid(True, axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig("charts/5_pipeline_breakdown.png", dpi=150)
    plt.close()


# --------------------------------------------------------- 6. QUALITY CHECKS
def bench_quality():
    # (a) knapsack: greedy vs DP on many random instances
    worse, gaps = 0, []
    trials = 200
    for seed in range(trials):
        p = random_parcels(15, names(30), seed)
        dp_v, _, _ = knapsack_dp(p, 50)
        gr_v, _ = knapsack_greedy(p, 50)
        if gr_v < dp_v:
            worse += 1
        gaps.append(gr_v / dp_v)
    RESULTS["quality_knapsack"] = {
        "trials": trials, "greedy_suboptimal": worse,
        "avg_greedy_over_dp": sum(gaps) / len(gaps), "min_greedy_over_dp": min(gaps)}

    # (b) route: nearest neighbour and 2-opt vs the true optimum
    rows = []
    for k in [5, 6, 7, 8]:
        nn_r, opt2_r = [], []
        for seed in range(20):
            city = random_city(40, seed=seed)
            rnd = random.Random(seed)
            stops = [DEPOT] + rnd.sample([n for n in city.nodes() if n != DEPOT], k)
            dist, _ = build_distance_table(city, stops)
            nn = nearest_neighbor(stops, DEPOT, dist)
            _, best = optimal_bruteforce(stops, DEPOT, dist)
            nn_r.append(tour_length(nn, dist) / best)
            opt2_r.append(tour_length(two_opt(nn, dist), dist) / best)
        rows.append({"stops": k,
                     "nn_avg": sum(nn_r) / 20, "nn_worst": max(nn_r),
                     "two_opt_avg": sum(opt2_r) / 20, "two_opt_worst": max(opt2_r)})
    RESULTS["quality_route"] = rows


if __name__ == "__main__":
    steps = [("sorting", bench_sorting), ("knapsack", bench_knapsack),
             ("dijkstra", bench_dijkstra), ("route planning", bench_tsp),
             ("pipeline", bench_pipeline), ("quality", bench_quality)]
    for name, fn in steps:
        t0 = time.perf_counter()
        print(f"Benchmarking {name} ...", end=" ", flush=True)
        fn()
        print(f"done ({time.perf_counter() - t0:.1f}s)")
    with open("results.json", "w") as f:
        json.dump(RESULTS, f, indent=2)
    print("\nSaved results.json and charts/*.png")
