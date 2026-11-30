"""
visualize.py  -  Draw the sample road map and the planned route as pictures.

    python visualize.py

Saves charts/0_road_map.png and charts/6_trip1_route.png (used in the report).
The (x, y) positions below are only for drawing - the algorithms use the
distances stored in the graph, not these coordinates.
"""

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from data import DEPOT, sample_city, sample_parcels
from planner import plan_trip

POSITIONS = {
    "Depot": (4, 4), "Station": (1.5, 5.5), "Market": (6.5, 5.5),
    "School": (4, 7.5), "Hospital": (4, 1.5), "Library": (0.5, 2.5),
    "Mall": (9, 6.5), "Park": (7, 3), "College": (5.8, -0.3),
    "Temple": (9.5, 2), "Stadium": (11, 4.5), "Airport": (12, 7.5),
}


def draw_network(ax, city, title):
    for u, nbrs in city.adj.items():
        for v, w in nbrs.items():
            if u < v:                                   # draw each road once
                (x1, y1), (x2, y2) = POSITIONS[u], POSITIONS[v]
                ax.plot([x1, x2], [y1, y2], color="#b8bec7", linewidth=2, zorder=1)
                ax.text((x1 + x2) / 2, (y1 + y2) / 2, str(w), fontsize=8,
                        ha="center", va="center", zorder=3,
                        bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none"))
    for name, (x, y) in POSITIONS.items():
        colour = "#d9480f" if name == DEPOT else "#1c7ed6"
        ax.scatter([x], [y], s=520, color=colour, zorder=4)
        ax.text(x, y - 0.55, name, ha="center", va="top", fontsize=9, fontweight="bold")
    ax.set_title(title, fontsize=12, fontweight="bold")
    ax.set_xlim(-0.8, 12.8)
    ax.set_ylim(-1.5, 8.4)
    ax.axis("off")


def main():
    os.makedirs("charts", exist_ok=True)
    city = sample_city()

    fig, ax = plt.subplots(figsize=(8, 5.2))
    draw_network(ax, city, "Road network (numbers = distance in km)")
    plt.tight_layout()
    plt.savefig("charts/0_road_map.png", dpi=150)
    plt.close()

    trip = plan_trip(sample_parcels(), city, DEPOT, 45)
    fig, ax = plt.subplots(figsize=(8, 5.2))
    draw_network(ax, city, f"Trip 1 route ({trip.tour_km:.0f} km): "
                           "red = roads driven, numbers = stop order")
    for a, b in zip(trip.road_path, trip.road_path[1:]):
        (x1, y1), (x2, y2) = POSITIONS[a], POSITIONS[b]
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1), zorder=2,
                    arrowprops=dict(arrowstyle="->", color="#e03131", lw=2.2,
                                    shrinkA=14, shrinkB=14))
    for order, stop in enumerate(trip.tour[1:-1], 1):
        x, y = POSITIONS[stop]
        ax.text(x, y, str(order), color="white", ha="center", va="center",
                fontsize=10, fontweight="bold", zorder=6)
    plt.tight_layout()
    plt.savefig("charts/6_trip1_route.png", dpi=150)
    plt.close()
    print("Saved charts/0_road_map.png and charts/6_trip1_route.png")


if __name__ == "__main__":
    main()
