import argparse
from src.data_loader import generate_synthetic_scenario, load_scenario_from_json
from src.pipeline import run_courier_pipeline


def format_execution_report(result: dict) -> str:
    lines = [
        "=" * 78,
        "INTELLIGENT COURIER PLANNING SYSTEM - EXECUTION TRACE",
        "=" * 78,
        f"Total Input Parcels : {result['input_parcel_count']}",
        f"Vehicle Max Capacity: {result['vehicle_capacity_kg']} kg\n",
        "--- PHASE 2A: PARCEL PRIORITIZATION (MERGE SORT) ---",
        f"Merge Sort Comparisons: {result['merge_comparisons']} | Quick Sort Comparisons: {result['quick_comparisons']}",
        f"{'Rank':<5} {'ID':<10} {'Destination':<20} {'Tier':<6} {'Deadline':<10} {'Wt(kg)':<8} {'Value':<8}",
        "-" * 78,
    ]
    for idx, p in enumerate(result["sorted_parcels"][:15], 1):
        lines.append(
            f"{idx:<5} {p.parcel_id:<10} {p.destination:<20} {p.priority_tier:<6} "
            f"{p.deadline_hrs:<10.1f} {p.weight:<8} {p.value:<8}"
        )
    if len(result["sorted_parcels"]) > 15:
        lines.append(f"... ({len(result['sorted_parcels']) - 15} more sorted parcels omitted)")

    kp = result["knapsack_result"]
    lines.extend([
        "\n--- PHASE 2B: OPTIMAL VEHICLE PACKING PLAN (0/1 KNAPSACK DP) ---",
        f"Selected Parcels : {len(kp['selected_parcels'])} / {result['input_parcel_count']}",
        f"Total Weight     : {kp['total_weight']} / {kp['max_capacity']} kg ({kp['utilization_pct']}% utilization)",
        f"Optimal DP Value : {kp['total_value']} (vs Greedy Baseline Value: {result['greedy_baseline_value']})",
        "Packed Manifest:",
    ])
    for p in kp["selected_parcels"]:
        lines.append(
            f"  - {p.parcel_id}: Dest={p.destination}, Weight={p.weight}kg, "
            f"Value={p.value}, Tier={p.priority_tier}, Deadline={p.deadline_hrs}h"
        )

    rt = result["routing_result"]
    lines.extend([
        "\n--- PHASE 3: SHORTEST PATHS (DIJKSTRA) & DELIVERY ROUTE (NN-TSP) ---",
        "Shortest Distances from Hub (Dijkstra):",
    ])
    for loc, d in sorted(rt["hub_dijkstra_distances"].items()):
        lines.append(f"  * {loc:<20}: {d:>6.1f} km  [{' -> '.join(rt['hub_dijkstra_paths'][loc])}]")

    lines.extend([
        f"\nDelivery Stop Sequence : {' -> '.join(rt['tour_stops'])}",
        f"Full Road Node Sequence: {' -> '.join(rt['full_road_sequence'])}",
        f"Total Route Distance   : {rt['total_distance_km']} km",
        "Leg-by-Leg Breakdown:",
    ])
    for idx, leg in enumerate(rt["leg_details"], 1):
        lines.append(
            f"  Leg {idx}: {leg['from']} -> {leg['to']} ({leg['distance_km']} km via {' -> '.join(leg['road_path'])})"
        )

    tm = result["timings"]
    lines.extend([
        "\n--- PHASE 4: RUNTIME PROFILING SUMMARY ---",
        f"  1. Merge Sort Prioritization : {tm['merge_sort_ms']:.4f} ms",
        f"  2. 0/1 Knapsack DP Packing   : {tm['knapsack_dp_ms']:.4f} ms",
        f"  3. Dijkstra + NN-TSP Routing : {tm['routing_dijkstra_tsp_ms']:.4f} ms",
        f"  Total End-to-End Runtime     : {tm['total_pipeline_ms']:.4f} ms",
        "=" * 78,
    ])
    return "\n".join(lines)


def run_benchmarks():
    configs = [
        ("Small (10 parcels, 7 nodes, 25kg)", 10, 7, 25),
        ("Medium (100 parcels, 15 nodes, 80kg)", 100, 15, 80),
        ("Large (500 parcels, 25 nodes, 150kg)", 500, 25, 150),
        ("XL (2000 parcels, 40 nodes, 300kg)", 2000, 40, 300),
    ]
    print(f"\n{'Dataset Scale':<38} | {'Sort(ms)':<10} | {'DP(ms)':<10} | {'Route(ms)':<10} | {'Total(ms)':<10}")
    print("-" * 88)
    for label, n_p, n_v, cap in configs:
        parcels, net, vcap = generate_synthetic_scenario(n_p, n_v, cap)
        res = run_courier_pipeline(parcels, net, vcap)
        t = res["timings"]
        print(
            f"{label:<38} | {t['merge_sort_ms']:<10.3f} | {t['knapsack_dp_ms']:<10.3f} | "
            f"{t['routing_dijkstra_tsp_ms']:<10.3f} | {t['total_pipeline_ms']:<10.3f}"
        )


def main():
    parser = argparse.ArgumentParser(description="Intelligent Courier Planning System")
    parser.add_argument("--dataset", type=str, default="data/small_dataset.json")
    parser.add_argument("--benchmark", action="store_true", help="Run multi-scale performance tests")
    args = parser.parse_args()

    if args.benchmark:
        run_benchmarks()
    else:
        parcels, network, capacity = load_scenario_from_json(args.dataset)
        result = run_courier_pipeline(parcels, network, capacity)
        print(format_execution_report(result))


if __name__ == "__main__":
    main()
