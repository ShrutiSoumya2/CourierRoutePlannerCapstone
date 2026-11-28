from typing import List, Tuple
from models import Parcel


def sort_parcels(parcels: List[Parcel]) -> List[Parcel]:
    
    return sorted(
        parcels,
        key=lambda p: (-p.priority, p.deadline, p.weight, p.parcel_id),
    )


def knapsack_pack_parcels(parcels: List[Parcel], max_weight: int) -> Tuple[int, int, List[Parcel]]:
    
    if max_weight < 0:
        raise ValueError("max_weight cannot be negative.")

    n = len(parcels)
    if n == 0 or max_weight == 0:
        return 0, 0, []

    
    dp = [[0] * (max_weight + 1) for _ in range(n + 1)]
    chosen = [[False] * (max_weight + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        parcel = parcels[i - 1]
        wt = parcel.weight
        val = parcel.priority
        for w in range(max_weight + 1):
            
            best = dp[i - 1][w]
            
            if wt <= w and dp[i - 1][w - wt] + val > best:
                best = dp[i - 1][w - wt] + val
                chosen[i][w] = True
            dp[i][w] = best

    
    selected: List[Parcel] = []
    w = max_weight
    for i in range(n, 0, -1):
        if chosen[i][w]:
            item = parcels[i - 1]
            selected.append(item)
            w -= item.weight

    selected.reverse()
    total_priority = dp[n][max_weight]
    total_weight = sum(p.weight for p in selected)
    return total_priority, total_weight, selected