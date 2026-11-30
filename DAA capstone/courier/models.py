from dataclasses import dataclass


@dataclass
class Parcel:
    pid: int
    dest: str        # delivery point (node name in the graph)
    weight: int      # in kg, kept integer so the knapsack table works
    value: int       # priority score, higher = more important
    deadline: int    # hours from dispatch time

    def __str__(self):
        return (f"P{self.pid:<3} -> {self.dest:<10} "
                f"w={self.weight:<3} value={self.value:<3} deadline={self.deadline}h")
