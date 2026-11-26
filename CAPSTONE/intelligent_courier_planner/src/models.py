from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional

@dataclass
class Parcel:
    parcel_id: str
    destination: str
    weight: int          # in kg (integer for DP table indexing)
    value: int           # priority/revenue score
    deadline_hrs: float  # delivery deadline in hours from dispatch
    priority_tier: int   # 1 (Express/Urgent), 2 (Standard), 3 (Economy)

    def composite_priority_key(self) -> Tuple[int, float, float]:
        """
        Sorting key:
        1. Lower priority_tier first (1 before 2)
        2. Earlier deadline_hrs first
        3. Higher value-to-weight density first (negative for ascending sort)
        """
        density = self.value / max(self.weight, 1)
        return (self.priority_tier, self.deadline_hrs, -density)


@dataclass
class DeliveryNetwork:
    hub: str
    locations: List[str]
    coordinates: Dict[str, Tuple[float, float]]
    adjacency_list: Dict[str, Dict[str, float]] = field(default_factory=dict)

    def add_edge(self, u: str, v: str, distance_km: float, bidirectional: bool = True):
        if u not in self.adjacency_list:
            self.adjacency_list[u] = {}
        self.adjacency_list[u][v] = distance_km
        if bidirectional:
            if v not in self.adjacency_list:
                self.adjacency_list[v] = {}
            self.adjacency_list[v][u] = distance_km
