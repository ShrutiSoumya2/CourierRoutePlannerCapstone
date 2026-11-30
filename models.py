"""
models.py  -  Data structures used by the Smart Courier Planner.

A Parcel is the basic unit of work. Each parcel has:
    pid          unique id
    destination  name of the delivery point (a node in the road graph)
    weight       weight in whole kg   (used as the knapsack "weight")
    deadline     hours left before it must be delivered (smaller = more urgent)
    priority     1 (low) ... 5 (high)

The 'value' of a parcel is how much we gain by putting it on the van TODAY.
Urgent + high priority parcels are worth more, so the knapsack prefers them.
"""

from dataclasses import dataclass


@dataclass
class Parcel:
    pid: int
    destination: str
    weight: int
    deadline: int
    priority: int

    @property
    def value(self) -> int:
        """Knapsack value = 10 points per priority level + bonus for urgency.

        Example: priority 5, deadline 2h  -> 50 + (24 - 2) = 72
                 priority 1, deadline 24h -> 10 + 0       = 10
        """
        return self.priority * 10 + max(0, 24 - self.deadline)

    def __str__(self) -> str:
        return (f"P{self.pid:<3} -> {self.destination:<9} "
                f"{self.weight:>3} kg  deadline {self.deadline:>2}h  "
                f"priority {self.priority}  value {self.value}")
