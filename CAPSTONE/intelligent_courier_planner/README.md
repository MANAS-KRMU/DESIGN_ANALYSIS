# Intelligent Courier Planning System

An integrated Python application combining **Merge Sort / Quick Sort**, **0/1 Knapsack Dynamic Programming**, **Dijkstra's Shortest-Path Algorithm**, and **Nearest-Neighbor TSP Approximation** to solve end-to-end courier parcel prioritization, vehicle packing, and route optimization.

## Folder Structure
- `main.py` — CLI entry point for running scenarios and multi-scale benchmarks
- `src/models.py` — `Parcel` and `DeliveryNetwork` data structures
- `src/sorting.py` — Merge Sort & Quick Sort prioritization engines
- `src/knapsack.py` — Bottom-Up 0/1 Knapsack DP & Greedy baseline comparison
- `src/routing.py` — Min-Heap Dijkstra shortest-path solver & Nearest-Neighbor TSP heuristic
- `src/data_loader.py` — JSON scenario loader & synthetic graph/parcel generator
- `src/pipeline.py` — End-to-end orchestrator with high-resolution runtime profiling
- `data/` — Sample JSON datasets (`small_dataset.json`, `medium_dataset.json`, `large_dataset.json`)
- `outputs/charts/` — Route network map (`delivery_route_map.png`) & runtime benchmark chart (`runtime_comparison.png`)
- `outputs/traces/` — Saved execution traces (`small_dataset_trace.txt`, `benchmark_results.txt`)

## Quick Start
```bash
# Run primary Delhi NCR 10-parcel scenario
python main.py --dataset data/small_dataset.json

# Run medium (100 parcels) or large (1000 parcels) scenarios
python main.py --dataset data/medium_dataset.json
python main.py --dataset data/large_dataset.json

# Run multi-scale runtime benchmark across all algorithmic stages
python main.py --benchmark
```
