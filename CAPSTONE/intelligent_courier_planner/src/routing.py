import heapq
from typing import Dict, List, Tuple, Set, Any
from src.models import DeliveryNetwork

def dijkstra_shortest_paths(network: DeliveryNetwork, source: str) -> Tuple[Dict[str, float], Dict[str, List[str]]]:
    """
    Computes single-source shortest paths using Dijkstra's Algorithm with a Min-Heap.
    Time Complexity: O((V + E) log V)
    """
    distances: Dict[str, float] = {node: float('inf') for node in network.locations}
    previous: Dict[str, str] = {}
    distances[source] = 0.0

    pq: List[Tuple[float, str]] = [(0.0, source)]

    while pq:
        curr_dist, u = heapq.heappop(pq)
        if curr_dist > distances[u]:
            continue

        for v, weight in network.adjacency_list.get(u, {}).items():
            alt = curr_dist + weight
            if alt < distances[v]:
                distances[v] = alt
                previous[v] = u
                heapq.heappush(pq, (alt, v))

    # Reconstruct paths
    paths: Dict[str, List[str]] = {}
    for target in network.locations:
        if distances[target] == float('inf'):
            paths[target] = []
            continue
        path = []
        curr = target
        while curr in previous:
            path.append(curr)
            curr = previous[curr]
        path.append(source)
        path.reverse()
        paths[target] = path

    return distances, paths


def nearest_neighbor_tsp(network: DeliveryNetwork, stop_nodes: Set[str]) -> Dict[str, Any]:
    """
    Approximates the Travelling Salesperson Problem (TSP) route starting and ending at the Hub
    using the Nearest-Neighbor Heuristic over Dijkstra shortest-path distances.
    Time Complexity: O(K^2 + K * (V + E) log V) where K is number of unique stops.
    """
    hub = network.hub
    required_stops = set(stop_nodes)
    required_stops.discard(hub)

    # Precompute all-pairs shortest paths among hub + required stops
    relevant_nodes = [hub] + sorted(list(required_stops))
    dist_matrix: Dict[str, Dict[str, float]] = {}
    path_matrix: Dict[str, Dict[str, List[str]]] = {}

    for node in relevant_nodes:
        dists, paths = dijkstra_shortest_paths(network, node)
        dist_matrix[node] = dists
        path_matrix[node] = paths

    unvisited = set(required_stops)
    current = hub
    tour_stops = [hub]
    full_road_sequence = [hub]
    leg_details = []
    total_distance = 0.0

    while unvisited:
        nearest_node = None
        min_dist = float('inf')
        for candidate in sorted(unvisited):
            d = dist_matrix[current][candidate]
            if d < min_dist:
                min_dist = d
                nearest_node = candidate

        if nearest_node is None or min_dist == float('inf'):
            raise ValueError(f"Unreachable stop(s) from {current}: {unvisited}")

        segment_path = path_matrix[current][nearest_node]
        full_road_sequence.extend(segment_path[1:])
        leg_details.append({
            "from": current,
            "to": nearest_node,
            "distance_km": round(min_dist, 2),
            "road_path": segment_path
        })
        total_distance += min_dist
        tour_stops.append(nearest_node)
        unvisited.remove(nearest_node)
        current = nearest_node

    # Return to Hub
    return_dist = dist_matrix[current][hub]
    return_path = path_matrix[current][hub]
    full_road_sequence.extend(return_path[1:])
    leg_details.append({
        "from": current,
        "to": hub,
        "distance_km": round(return_dist, 2),
        "road_path": return_path
    })
    total_distance += return_dist
    tour_stops.append(hub)

    return {
        "tour_stops": tour_stops,
        "full_road_sequence": full_road_sequence,
        "leg_details": leg_details,
        "total_distance_km": round(total_distance, 2),
        "hub_dijkstra_distances": dist_matrix[hub],
        "hub_dijkstra_paths": path_matrix[hub]
    }
