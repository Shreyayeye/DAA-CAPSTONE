"""Sorting algorithms used for parcel prioritisation (Phase 2).

Merge sort is the one used by the planner: it is O(n log n) in every case
and it is stable, so parcels with the same key keep their original order.
Insertion sort and quick sort are here only so we can compare runtimes.
"""
import random


def merge_sort(arr, key=lambda x: x):
    if len(arr) <= 1:
        return list(arr)

    mid = len(arr) // 2
    left = merge_sort(arr[:mid], key)
    right = merge_sort(arr[mid:], key)

    # merge the two sorted halves
    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):   # <= keeps it stable
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def insertion_sort(arr, key=lambda x: x):
    a = list(arr)
    for i in range(1, len(a)):
        cur = a[i]
        j = i - 1
        while j >= 0 and key(a[j]) > key(cur):
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = cur
    return a


def quick_sort(arr, key=lambda x: x):
    a = list(arr)
    _quick(a, 0, len(a) - 1, key)
    return a


def _quick(a, lo, hi, key):
    while lo < hi:
        # random pivot so already-sorted input doesn't give O(n^2)
        p = random.randint(lo, hi)
        a[p], a[hi] = a[hi], a[p]
        pivot = key(a[hi])

        i = lo
        for j in range(lo, hi):
            if key(a[j]) < pivot:
                a[i], a[j] = a[j], a[i]
                i += 1
        a[i], a[hi] = a[hi], a[i]

        # recurse on the smaller part, loop on the bigger one
        if i - lo < hi - i:
            _quick(a, lo, i - 1, key)
            lo = i + 1
        else:
            _quick(a, i + 1, hi, key)
            hi = i - 1


def parcel_key(p):
    """Earliest deadline first; if equal, higher priority value first."""
    return (p.deadline, -p.value)


def sort_parcels(parcels):
    return merge_sort(parcels, key=parcel_key)
