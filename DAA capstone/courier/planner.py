"""Puts everything together: sort -> knapsack -> dijkstra -> nearest neighbour."""
import csv
import time

from courier.models import Parcel
from courier.sorting import sort_parcels
from courier.knapsack import knapsack
from courier.tsp import nearest_neighbor_route


def load_parcels(path):
    parcels = []
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            parcels.append(Parcel(
                pid=int(row["id"]),
                dest=row["dest"].strip(),
                weight=int(row["weight"]),
                value=int(row["value"]),
                deadline=int(row["deadline"]),
            ))
    return parcels


def plan_trip(parcels, graph, capacity, depot="Depot"):
    """Returns a dict with every intermediate result + the time taken by each step."""
    timings = {}

    t = time.perf_counter()
    sorted_parcels = sort_parcels(parcels)
    timings["sorting"] = time.perf_counter() - t

    t = time.perf_counter()
    chosen, best_value, dp = knapsack(sorted_parcels, capacity)
    timings["knapsack"] = time.perf_counter() - t

    stops = {p.dest for p in chosen}

    t = time.perf_counter()
    order, distance, full_path = nearest_neighbor_route(graph, depot, stops)
    timings["routing"] = time.perf_counter() - t

    left_behind = [p for p in sorted_parcels if p not in chosen]

    return {
        "sorted": sorted_parcels,
        "chosen": chosen,
        "left_behind": left_behind,
        "best_value": best_value,
        "dp": dp,
        "order": order,
        "distance": distance,
        "full_path": full_path,
        "timings": timings,
    }
