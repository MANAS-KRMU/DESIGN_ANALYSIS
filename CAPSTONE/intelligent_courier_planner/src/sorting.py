from typing import List, Tuple
from src.models import Parcel

def merge_sort_parcels(parcels: List[Parcel]) -> Tuple[List[Parcel], int]:
    """
    Sorts parcels using Merge Sort (O(N log N) worst-case guaranteed, stable).
    Returns sorted list and comparison count.
    """
    comparisons = [0]

    def _merge(left: List[Parcel], right: List[Parcel]) -> List[Parcel]:
        merged = []
        i = j = 0
        while i < len(left) and j < len(right):
            comparisons[0] += 1
            if left[i].composite_priority_key() <= right[j].composite_priority_key():
                merged.append(left[i])
                i += 1
            else:
                merged.append(right[j])
                j += 1
        merged.extend(left[i:])
        merged.extend(right[j:])
        return merged

    def _sort(arr: List[Parcel]) -> List[Parcel]:
        if len(arr) <= 1:
            return arr
        mid = len(arr) // 2
        left = _sort(arr[:mid])
        right = _sort(arr[mid:])
        return _merge(left, right)

    return _sort(parcels), comparisons[0]


def quick_sort_parcels(parcels: List[Parcel]) -> Tuple[List[Parcel], int]:
    """
    Sorts parcels using Quick Sort (for algorithmic benchmarking against Merge Sort).
    """
    comparisons = [0]

    def _qsort(arr: List[Parcel]) -> List[Parcel]:
        if len(arr) <= 1:
            return arr
        pivot = arr[len(arr) // 2].composite_priority_key()
        left, middle, right = [], [], []
        for item in arr:
            comparisons[0] += 1
            key = item.composite_priority_key()
            if key < pivot:
                left.append(item)
            elif key > pivot:
                right.append(item)
            else:
                middle.append(item)
        return _qsort(left) + middle + _qsort(right)

    return _qsort(parcels), comparisons[0]
