"""
knapsack.py  -  0/1 Knapsack by Dynamic Programming (used for box filling).

Problem: the van can carry at most `capacity` kg. Each parcel has a weight and
a value. Choose the set of parcels with the MAXIMUM total value whose total
weight fits in the van. A parcel is either taken or left (0/1) - no splitting.

DP idea:
    dp[i][c] = best total value using only the first i parcels with a van of
               capacity c.
    Either we skip parcel i:           dp[i][c] = dp[i-1][c]
    or (if it fits) we take parcel i:  dp[i][c] = dp[i-1][c-w] + v
    and we keep the larger of the two.

Time  : O(n * capacity)        Space : O(n * capacity)
"""

from itertools import combinations


def knapsack_dp(parcels, capacity):
    """Return (best_value, chosen_parcels, dp_table)."""
    n = len(parcels)
    # (n+1) rows x (capacity+1) columns, all zeros to start
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        w = parcels[i - 1].weight
        v = parcels[i - 1].value
        for c in range(capacity + 1):
            dp[i][c] = dp[i - 1][c]                       # option 1: skip
            if w <= c:                                    # option 2: take
                dp[i][c] = max(dp[i][c], dp[i - 1][c - w] + v)

    # Backtracking: walk the table from the bottom-right to find WHICH parcels
    # were taken. If the value changed between row i-1 and row i, parcel i
    # must have been taken.
    chosen = []
    c = capacity
    for i in range(n, 0, -1):
        if dp[i][c] != dp[i - 1][c]:
            chosen.append(parcels[i - 1])
            c -= parcels[i - 1].weight
    chosen.reverse()
    return dp[n][capacity], chosen, dp


def knapsack_greedy(parcels, capacity):
    """Greedy comparison: take parcels in order of value-per-kg while they fit.
    Fast (O(n log n)) but NOT always optimal - used to show why DP is needed."""
    ranked = sorted(parcels, key=lambda p: p.value / p.weight, reverse=True)
    chosen, used = [], 0
    for p in ranked:
        if used + p.weight <= capacity:
            chosen.append(p)
            used += p.weight
    return sum(p.value for p in chosen), chosen


def knapsack_bruteforce(parcels, capacity):
    """Try every subset (2^n). Only for tiny inputs - proves DP is correct."""
    best_value, best_set = 0, []
    for r in range(len(parcels) + 1):
        for subset in combinations(parcels, r):
            if sum(p.weight for p in subset) <= capacity:
                value = sum(p.value for p in subset)
                if value > best_value:
                    best_value, best_set = value, list(subset)
    return best_value, best_set
