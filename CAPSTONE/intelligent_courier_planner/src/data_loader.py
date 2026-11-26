import json
import random
from typing import Tuple, List
from src.models import Parcel, DeliveryNetwork

def load_scenario_from_json(filepath: str) -> Tuple[List[Parcel], DeliveryNetwork, int]:
    with open(filepath, "r") as f:
        data = json.load(f)

    net_data = data["network"]
    network = DeliveryNetwork(
        hub=net_data["hub"],
        locations=net_data["locations"],
        coordinates={k: tuple(v) for k, v in net_data["coordinates"].items()}
    )
    for u, v, dist in net_data["edges"]:
        network.add_edge(u, v, dist, bidirectional=True)

    parcels = [
        Parcel(
            parcel_id=p["parcel_id"],
            destination=p["destination"],
            weight=int(p["weight"]),
            value=int(p["value"]),
            deadline_hrs=float(p["deadline_hrs"]),
            priority_tier=int(p["priority_tier"])
        )
        for p in data["parcels"]
    ]
    return parcels, network, int(data["vehicle_capacity_kg"])


def generate_synthetic_scenario(
    num_parcels: int,
    num_nodes: int,
    vehicle_capacity: int,
    seed: int = 42
) -> Tuple[List[Parcel], DeliveryNetwork, int]:
    rng = random.Random(seed)
    hub = "Hub_Central"
    locations = [hub] + [f"Zone_{i:02d}" for i in range(1, num_nodes)]
    coords = {hub: (50.0, 50.0)}
    for loc in locations[1:]:
        coords[loc] = (round(rng.uniform(0, 100), 1), round(rng.uniform(0, 100), 1))

    network = DeliveryNetwork(hub=hub, locations=locations, coordinates=coords)

    # Ensure connected spanning tree first
    for i in range(1, len(locations)):
        parent = locations[rng.randint(0, i - 1)]
        curr = locations[i]
        dx = coords[parent][0] - coords[curr][0]
        dy = coords[parent][1] - coords[curr][1]
        dist = round(max(1.5, (dx**2 + dy**2) ** 0.5), 1)
        network.add_edge(parent, curr, dist)

    # Add extra cross-edges (~35% density)
    for i in range(len(locations)):
        for j in range(i + 2, len(locations)):
            if rng.random() < 0.35:
                u, v = locations[i], locations[j]
                dx = coords[u][0] - coords[v][0]
                dy = coords[u][1] - coords[v][1]
                dist = round(max(1.5, (dx**2 + dy**2) ** 0.5), 1)
                network.add_edge(u, v, dist)

    parcels = []
    for idx in range(1, num_parcels + 1):
        dest = rng.choice(locations[1:])
        weight = rng.randint(1, 15)
        tier = rng.choices([1, 2, 3], weights=[0.3, 0.45, 0.25])[0]
        deadline = round(rng.uniform(1.0, 8.0) if tier == 1 else rng.uniform(2.0, 12.0), 1)
        value = rng.randint(30, 150) + (3 - tier) * 25
        parcels.append(Parcel(
            parcel_id=f"PKG-{idx:04d}",
            destination=dest,
            weight=weight,
            value=value,
            deadline_hrs=deadline,
            priority_tier=tier
        ))

    return parcels, network, vehicle_capacity
