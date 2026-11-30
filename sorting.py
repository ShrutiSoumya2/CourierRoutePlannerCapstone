"""
sorting.py  -  Sorting algorithms written from scratch.

We implement two divide-and-conquer sorts:

1. merge_sort  - O(n log n) in the best, average AND worst case. It is STABLE
                 (equal items keep their original order), which is why it is
                 our main algorithm for sorting parcels.
2. quick_sort  - O(n log n) on average, O(n^2) worst case. Used for comparison
                 in the performance tests (Phase 4).

Both accept a `key` function, exactly like Python's built-in sorted().
"""

import random


def merge_sort(items, key=lambda x: x):
    """Return a NEW list with the items sorted (ascending) by key."""
    if len(items) <= 1:                      # base case: already sorted
        return list(items)

    mid = len(items) // 2                    # divide
    left = merge_sort(items[:mid], key)      # conquer (sort each half)
    right = merge_sort(items[mid:], key)
    return _merge(left, right, key)          # combine


def _merge(left, right, key):
    """Merge two sorted lists into one sorted list in O(n) time."""
    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        # '<=' keeps the sort stable: on a tie take from the LEFT list first
        if key(left[i]) <= key(right[j]):
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    merged.extend(left[i:])                  # copy whatever is left over
    merged.extend(right[j:])
    return merged


def quick_sort(items, key=lambda x: x):
    """Return a NEW list sorted by key using randomised 3-way quick sort."""
    if len(items) <= 1:
        return list(items)

    pivot = key(items[random.randrange(len(items))])   # random pivot avoids
    less = [x for x in items if key(x) < pivot]        # the O(n^2) worst case
    equal = [x for x in items if key(x) == pivot]      # on sorted input
    greater = [x for x in items if key(x) > pivot]
    return quick_sort(less, key) + equal + quick_sort(greater, key)


def parcel_priority_key(parcel):
    """Sort key for parcels: earliest deadline first; ties -> higher priority."""
    return (parcel.deadline, -parcel.priority)
