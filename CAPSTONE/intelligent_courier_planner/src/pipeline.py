import time
import json
from typing import List, Dict, Any
from src.models import Parcel, DeliveryNetwork
from src.sorting import merge_sort_parcels, quick_sort_parcels
from src.knapsack import solve_01_knapsack, solve_greedy_knapsack_baseline
from src.routing import nearest_neighbor_tsp

def run_courier_pipeline(parcels: List[Parcel], network: DeliveryNetwork, vehicle_capacity: int) -> Dict[str, Any]:
    """
    Executes the end-to-end Intelligent Courier Planning Pipeline and profiles each phase.
    """
    timings = {}

    # Phase 2A: Parcel Prioritization via Merge Sort
    t0 = time.perf_counter()
    sorted_parcels, merge_comparisons = merge_sort_parcels(parcels)
    t1 = time.perf_counter()
    timings["merge_sort_ms"] = (t1 - t0) * 1000.0

    # Benchmark Quick Sort for comparison
    t0_qs = time.perf_counter()
    _, quick_comparisons = quick_sort_parcels(parcels)
    t1_qs = time.perf_counter()
    timings["quick_sort_ms"] = (t1_qs - t0_qs) * 1000.0

    # Phase 2B: Optimal Box/Vehicle Filling via 0/1 Dynamic Programming Knapsack
    t2 = time.perf_counter()
    knapsack_result = solve_01_knapsack(sorted_parcels, vehicle_capacity)
    t3 = time.perf_counter()
    timings["knapsack_dp_ms"] = (t3 - t2) * 1000.0

    # Greedy Knapsack baseline comparison
    greedy_result = solve_greedy_knapsack_baseline(sorted_parcels, vehicle_capacity)

    # Phase 3: Shortest Path (Dijkstra) + Delivery Route Sequence (Nearest-Neighbor TSP)
    selected_parcels = knapsack_result["selected_parcels"]
    target_stops = {p.destination for p in selected_parcels}

    t4 = time.perf_counter()
    routing_result = nearest_neighbor_tsp(network, target_stops)
    t5 = time.perf_counter()
    timings["routing_dijkstra_tsp_ms"] = (t5 - t4) * 1000.0

    timings["total_pipeline_ms"] = (
        timings["merge_sort_ms"] + timings["knapsack_dp_ms"] + timings["routing_dijkstra_tsp_ms"]
    )

    return {
        "input_parcel_count": len(parcels),
        "vehicle_capacity_kg": vehicle_capacity,
        "sorted_parcels": sorted_parcels,
        "merge_comparisons": merge_comparisons,
        "quick_comparisons": quick_comparisons,
        "knapsack_result": knapsack_result,
        "greedy_baseline_value": greedy_result["total_value"],
        "routing_result": routing_result,
        "timings": timings
    }
