# Smart Courier Planner

A Python prototype of an intelligent courier planning system, built for the
*Analysis and Design of Algorithms* capstone. Given a list of parcels and a road
map, it produces:

1. a **prioritised parcel order** (Merge Sort),
2. an **optimal packing plan** for the van (0/1 Knapsack, Dynamic Programming),
3. **shortest road distances** between delivery points (Dijkstra's Algorithm),
4. an **ordered delivery route** (Nearest-Neighbour TSP approximation),
5. runtime measurements, correctness tests and an optimisation (2-opt).

## How to run

Requires Python 3.9+ . Only the charts need an extra package:

```bash
pip install matplotlib        # only needed for benchmark.py and visualize.py

python main.py                # full demo with output traces (Phases 1-3)
python tests.py               # 17 correctness tests
python benchmark.py           # Phase 4: runtimes, quality checks, charts
python visualize.py           # draws the road map and the planned route
```

## Project structure

| File            | What it contains                                              |
|-----------------|---------------------------------------------------------------|
| `models.py`     | `Parcel` class and the value formula                          |
| `sorting.py`    | Merge sort, quick sort, parcel sort key                       |
| `knapsack.py`   | Knapsack DP (+ greedy and brute force for comparison)         |
| `graph.py`      | Adjacency-list graph, Dijkstra, path reconstruction           |
| `tsp.py`        | Nearest neighbour, 2-opt, brute-force optimum, distance table |
| `data.py`       | Sample dataset and seeded random dataset generators           |
| `planner.py`    | The pipeline that joins all the algorithms                    |
| `main.py`       | Demo that prints the output trace for each phase              |
| `tests.py`      | Unit tests                                                    |
| `benchmark.py`  | Performance testing, writes `results.json` and `charts/`      |
| `visualize.py`  | Draws the map and route                                       |
| `sample_output.txt`, `test_output.txt`, `results.json`, `charts/` | Saved evidence from a real run |

## How the pipeline works

```
parcels -> Merge Sort -> Knapsack DP -> Dijkstra -> Nearest Neighbour -> route + packing plan
           (urgency)     (what fits)    (distances)  (visiting order)
```

* **Value of a parcel** = `priority * 10 + (24 - deadline_hours)`, so urgent,
  high-priority parcels are worth more.
* The van has a weight limit. Knapsack DP picks the set of parcels with the
  highest total value that fits. Parcels that do not fit wait for the next trip.
* Dijkstra is run from the depot and from each delivery point to build a table
  of shortest road distances between them.
* Nearest neighbour builds the tour: always go to the closest unvisited stop,
  then return to the depot. It is fast but not always optimal, so `2-opt`
  is provided as an improvement and compared with the true optimum.

## Complexity summary

| Step                | Time                         |
|---------------------|------------------------------|
| Merge sort          | O(n log n)                   |
| Knapsack DP         | O(n * W)  (W = van capacity) |
| Dijkstra (1 source) | O((V + E) log V)             |
| Distance table      | k + 1 runs of Dijkstra       |
| Nearest neighbour   | O(k^2)                       |
| 2-opt (per pass)    | O(k^2)                       |

## Assumptions and limitations

* Roads are two-way with fixed distances (no traffic, no one-way streets).
* All parcels start at the depot; the van returns to the depot after each trip.
* Deadlines are not re-calculated between trips (each trip re-plans the
  remaining parcels using the same urgency values).
* Parcels heavier than the van capacity are reported as undeliverable.
