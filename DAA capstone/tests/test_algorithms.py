import itertools
import random

from courier.models import Parcel
from courier.sorting import merge_sort, insertion_sort, quick_sort, sort_parcels
from courier.knapsack import knapsack
from courier.graph import Graph, load_graph
from courier.dijkstra import dijkstra, get_path
from courier.tsp import nearest_neighbor_route
from courier.planner import load_parcels, plan_trip


def small_graph():
    g = Graph()
    g.add_edge("A", "B", 4)
    g.add_edge("A", "C", 1)
    g.add_edge("C", "B", 2)
    g.add_edge("B", "D", 5)
    g.add_edge("C", "D", 8)
    return g


# ---------- sorting ----------
def test_sorts_match_python_sorted():
    random.seed(0)
    data = [random.randint(0, 100) for _ in range(200)]
    assert merge_sort(data) == sorted(data)
    assert insertion_sort(data) == sorted(data)
    assert quick_sort(data) == sorted(data)


def test_sorts_handle_empty_and_single():
    for f in (merge_sort, insertion_sort, quick_sort):
        assert f([]) == []
        assert f([7]) == [7]


def test_merge_sort_is_stable():
    pairs = [(1, "a"), (0, "b"), (1, "c"), (0, "d")]
    out = merge_sort(pairs, key=lambda x: x[0])
    assert out == [(0, "b"), (0, "d"), (1, "a"), (1, "c")]


def test_parcel_sort_order():
    ps = [Parcel(1, "X", 1, 10, 5), Parcel(2, "X", 1, 50, 2), Parcel(3, "X", 1, 90, 2)]
    assert [p.pid for p in sort_parcels(ps)] == [3, 2, 1]


# ---------- knapsack ----------
def brute_force(parcels, cap):
    best = 0
    for r in range(len(parcels) + 1):
        for combo in itertools.combinations(parcels, r):
            if sum(p.weight for p in combo) <= cap:
                best = max(best, sum(p.value for p in combo))
    return best


def test_knapsack_matches_brute_force():
    random.seed(1)
    for _ in range(30):
        ps = [Parcel(i, "X", random.randint(1, 10), random.randint(1, 50), 1) for i in range(8)]
        cap = random.randint(5, 30)
        chosen, value, _ = knapsack(ps, cap)
        assert value == brute_force(ps, cap)
        assert sum(p.weight for p in chosen) <= cap
        assert sum(p.value for p in chosen) == value


def test_knapsack_zero_capacity():
    ps = [Parcel(1, "X", 3, 10, 1)]
    chosen, value, _ = knapsack(ps, 0)
    assert chosen == [] and value == 0


# ---------- dijkstra / tsp ----------
def test_dijkstra_distances_and_path():
    dist, prev = dijkstra(small_graph(), "A")
    assert dist["B"] == 3          # A -> C -> B
    assert dist["D"] == 8          # A -> C -> B -> D
    assert get_path(prev, "A", "D") == ["A", "C", "B", "D"]


def test_dijkstra_unreachable():
    g = small_graph()
    g.add_edge("X", "Y", 1)
    dist, prev = dijkstra(g, "A")
    assert dist["X"] == float("inf")
    assert get_path(prev, "A", "X") == []


def test_nearest_neighbor_route():
    order, total, path = nearest_neighbor_route(small_graph(), "A", ["B", "D"])
    assert order == ["A", "B", "D", "A"]
    assert total == 3 + 5 + 8
    assert path[0] == "A" and path[-1] == "A"


# ---------- whole pipeline ----------
def test_full_plan_on_sample_data():
    parcels = load_parcels("data/parcels_small.csv")
    graph = load_graph("data/graph_small.csv")
    res = plan_trip(parcels, graph, 20)
    assert res["best_value"] == 265
    assert sum(p.weight for p in res["chosen"]) <= 20
    assert res["order"][0] == "Depot" and res["order"][-1] == "Depot"
    # every chosen destination must be visited
    assert {p.dest for p in res["chosen"]} <= set(res["order"])
