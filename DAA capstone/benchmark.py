"""Runtime tests for each major step (Phase 4). Saves charts to results/charts/.

    python benchmark.py
"""
import random
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from courier.models import Parcel
from courier.sorting import merge_sort, insertion_sort, quick_sort, parcel_key
from courier.knapsack import knapsack
from courier.dijkstra import dijkstra
from courier.tsp import nearest_neighbor_route
from courier.planner import plan_trip
from generate_data import make_graph
from courier.graph import Graph

random.seed(42)
CHARTS = "results/charts"


def timeit(fn, repeat=3):
    """best of a few runs, in milliseconds"""
    best = float("inf")
    for _ in range(repeat):
        t = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - t)
    return best * 1000


def random_parcels(n, nodes=None):
    nodes = nodes or ["A", "B", "C"]
    return [Parcel(i, random.choice(nodes), random.randint(1, 15),
                   random.randint(10, 100), random.randint(1, 24)) for i in range(n)]


def build_graph(num_nodes):
    nodes, edges = make_graph(num_nodes, num_nodes * 2, seed=num_nodes)
    g = Graph()
    for (a, b), w in edges.items():
        g.add_edge(a, b, w)
    return g, nodes


def line_chart(xs, series, title, xlabel, fname, logy=False):
    plt.figure(figsize=(7, 4.5))
    for label, ys in series.items():
        plt.plot(xs, ys, marker="o", label=label)
    plt.title(title)
    plt.xlabel(xlabel)
    plt.ylabel("time (ms)")
    if logy:
        plt.yscale("log")
    plt.grid(True, alpha=0.3)
    if len(series) > 1:
        plt.legend()
    plt.tight_layout()
    plt.savefig(f"{CHARTS}/{fname}", dpi=130)
    plt.close()


def bench_sorting():
    sizes = [100, 250, 500, 1000, 2000, 4000]
    res = {"insertion sort": [], "merge sort": [], "quick sort": []}
    for n in sizes:
        data = random_parcels(n)
        res["insertion sort"].append(timeit(lambda: insertion_sort(data, parcel_key)))
        res["merge sort"].append(timeit(lambda: merge_sort(data, parcel_key)))
        res["quick sort"].append(timeit(lambda: quick_sort(data, parcel_key)))
    line_chart(sizes, res, "Sorting parcels: runtime vs number of parcels",
               "number of parcels (n)", "sorting.png")
    return sizes, res


def bench_knapsack():
    sizes = [50, 100, 200, 400, 800]
    cap = 200
    res_n = {"knapsack (capacity=200)": []}
    for n in sizes:
        data = random_parcels(n)
        res_n["knapsack (capacity=200)"].append(timeit(lambda: knapsack(data, cap)))
    line_chart(sizes, res_n, "Knapsack: runtime vs number of parcels",
               "number of parcels (n)", "knapsack_n.png")

    caps = [50, 100, 200, 400, 800]
    data = random_parcels(200)
    res_w = {"knapsack (n=200)": [timeit(lambda c=c: knapsack(data, c)) for c in caps]}
    line_chart(caps, res_w, "Knapsack: runtime vs van capacity",
               "capacity W (kg)", "knapsack_capacity.png")
    return sizes, res_n, caps, res_w


def bench_graph():
    sizes = [50, 100, 200, 400, 800, 1600]
    dj, tsp = [], []
    for n in sizes:
        g, nodes = build_graph(n)
        dj.append(timeit(lambda: dijkstra(g, "Depot")))
        stops = random.sample(nodes[1:], min(30, n - 1))
        tsp.append(timeit(lambda: nearest_neighbor_route(g, "Depot", stops), repeat=2))
    line_chart(sizes, {"Dijkstra (single source)": dj,
                       "Nearest-neighbour route (30 stops)": tsp},
               "Graph algorithms: runtime vs number of nodes",
               "number of nodes (V)", "graph.png")

    # TSP runtime as number of stops grows, graph fixed
    g, nodes = build_graph(400)
    ks = [5, 10, 20, 40, 80, 160]
    tk = [timeit(lambda k=k: nearest_neighbor_route(g, "Depot", random.sample(nodes[1:], k)),
                 repeat=2) for k in ks]
    line_chart(ks, {"Nearest-neighbour (V=400)": tk},
               "Nearest-neighbour route: runtime vs number of stops",
               "number of stops (k)", "tsp_stops.png")
    return sizes, dj, tsp, ks, tk


def bench_pipeline():
    """Whole pipeline on a few dataset sizes, split by step (stacked bar)."""
    cases = [(50, 20), (200, 40), (500, 80), (1000, 120)]   # (parcels, nodes)
    labels, s, k, r = [], [], [], []
    for n_parcels, n_nodes in cases:
        g, nodes = build_graph(n_nodes)
        parcels = random_parcels(n_parcels, nodes[1:])
        out = plan_trip(parcels, g, capacity=100)
        labels.append(f"{n_parcels}p/{n_nodes}n")
        s.append(out["timings"]["sorting"] * 1000)
        k.append(out["timings"]["knapsack"] * 1000)
        r.append(out["timings"]["routing"] * 1000)

    plt.figure(figsize=(7, 4.5))
    plt.bar(labels, s, label="sorting")
    plt.bar(labels, k, bottom=s, label="knapsack")
    plt.bar(labels, r, bottom=[a + b for a, b in zip(s, k)], label="routing")
    plt.title("Full pipeline: time spent in each step")
    plt.xlabel("dataset (parcels / graph nodes)")
    plt.ylabel("time (ms)")
    plt.legend()
    plt.tight_layout()
    plt.savefig(f"{CHARTS}/pipeline.png", dpi=130)
    plt.close()
    return labels, s, k, r


def print_table(title, header, rows):
    print(f"\n{title}")
    print("  " + "".join(f"{h:>16}" for h in header))
    for row in rows:
        print("  " + "".join(f"{v:>16.3f}" if isinstance(v, float) else f"{v:>16}" for v in row))


if __name__ == "__main__":
    sizes, res = bench_sorting()
    print_table("Sorting (ms)", ["n"] + list(res), zip(sizes, *res.values()))

    sizes, res_n, caps, res_w = bench_knapsack()
    print_table("Knapsack vs n, W=200 (ms)", ["n", "time"], zip(sizes, *res_n.values()))
    print_table("Knapsack vs W, n=200 (ms)", ["W", "time"], zip(caps, *res_w.values()))

    sizes, dj, tsp, ks, tk = bench_graph()
    print_table("Graph algorithms vs V (ms)", ["V", "dijkstra", "NN route(30)"], zip(sizes, dj, tsp))
    print_table("NN route vs stops, V=400 (ms)", ["k", "time"], zip(ks, tk))

    labels, s, k, r = bench_pipeline()
    print_table("Pipeline (ms)", ["dataset", "sort", "knapsack", "routing"], zip(labels, s, k, r))
    print(f"\ncharts saved in {CHARTS}/")
