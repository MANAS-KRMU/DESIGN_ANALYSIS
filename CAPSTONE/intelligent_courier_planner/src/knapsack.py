from typing import List, Tuple, Dict, Any
from src.models import Parcel

def solve_01_knapsack(parcels: List[Parcel], max_capacity: int) -> Dict[str, Any]:
    """
    Solves the 0/1 Knapsack problem using Bottom-Up Dynamic Programming.
    Time Complexity: O(N * W)
    Space Complexity: O(N * W) to allow full DP table inspection and backtracking.
    """
    n = len(parcels)
    dp = [[0] * (max_capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        parcel = parcels[i - 1]
        w = parcel.weight
        v = parcel.value
        for cap in range(max_capacity + 1):
            if w <= cap:
                include_val = v + dp[i - 1][cap - w]
                exclude_val = dp[i - 1][cap]
                dp[i][cap] = max(include_val, exclude_val)
            else:
                dp[i][cap] = dp[i - 1][cap]

    # Backtrack to find selected parcels
    selected_parcels: List[Parcel] = []
    cap = max_capacity
    for i in range(n, 0, -1):
        if dp[i][cap] != dp[i - 1][cap]:
            parcel = parcels[i - 1]
            selected_parcels.append(parcel)
            cap -= parcel.weight

    selected_parcels.reverse()
    total_weight = sum(p.weight for p in selected_parcels)
    total_value = dp[n][max_capacity]

    return {
        "selected_parcels": selected_parcels,
        "total_value": total_value,
        "total_weight": total_weight,
        "max_capacity": max_capacity,
        "utilization_pct": round((total_weight / max_capacity) * 100, 2) if max_capacity > 0 else 0.0,
        "dp_table": dp
    }


def solve_greedy_knapsack_baseline(parcels: List[Parcel], max_capacity: int) -> Dict[str, Any]:
    """
    Greedy baseline (picks highest value/weight ratio first) for comparison against DP.
    """
    sorted_by_ratio = sorted(parcels, key=lambda p: p.value / max(p.weight, 1), reverse=True)
    selected = []
    current_weight = 0
    total_value = 0
    for p in sorted_by_ratio:
        if current_weight + p.weight <= max_capacity:
            selected.append(p)
            current_weight += p.weight
            total_value += p.value
    return {
        "selected_parcels": selected,
        "total_value": total_value,
        "total_weight": current_weight
    }
