"""Mini-Courier Planner - command line entry point.

Example:
    python main.py
    python main.py --parcels data/parcels_large.csv --graph data/graph_large.csv --capacity 100
"""
import argparse

from courier.graph import load_graph
from courier.planner import load_parcels, plan_trip
from courier.knapsack import print_dp_table


def main():
    ap = argparse.ArgumentParser(description="Mini-Courier Planner")
    ap.add_argument("--parcels", default="data/parcels_small.csv")
    ap.add_argument("--graph", default="data/graph_small.csv")
    ap.add_argument("--capacity", type=int, default=20, help="van capacity in kg")
    ap.add_argument("--depot", default="Depot")
    ap.add_argument("--show-dp", action="store_true", help="print part of the DP table")
    args = ap.parse_args()

    parcels = load_parcels(args.parcels)
    graph = load_graph(args.graph)
    res = plan_trip(parcels, graph, args.capacity, args.depot)

    print("=" * 60)
    print(f"Parcels loaded : {len(parcels)}")
    print(f"Graph          : {len(graph.nodes())} nodes, {graph.num_edges()} edges")
    print(f"Van capacity   : {args.capacity} kg")
    print("=" * 60)

    # only print every parcel for small inputs
    small = len(parcels) <= 30

    print("\n[1] Parcels sorted by deadline (then priority)")
    if small:
        for p in res["sorted"]:
            print("   ", p)
    else:
        print("    (too many to print, first 5 shown)")
        for p in res["sorted"][:5]:
            print("   ", p)

    print("\n[2] Knapsack - parcels loaded for this trip")
    if small:
        for p in res["chosen"]:
            print("   ", p)
    print(f"    parcels loaded : {len(res['chosen'])}")
    print(f"    total weight   : {sum(p.weight for p in res['chosen'])} / {args.capacity} kg")
    print(f"    total priority : {res['best_value']}")
    print(f"    left behind    : {len(res['left_behind'])} parcels")
    if args.show_dp and small:
        print("\n    DP table (top-left part):")
        print_dp_table(res["sorted"], res["dp"], args.capacity)

    print("\n[3] Delivery route (Dijkstra + nearest neighbour)")
    print("    stop order :", " -> ".join(res["order"]))
    if small:
        print("    full path  :", " -> ".join(res["full_path"]))
    print(f"    total distance : {res['distance']:.1f} km")

    print("\n[4] Time taken by each step")
    for step, secs in res["timings"].items():
        print(f"    {step:<10} {secs * 1000:.3f} ms")


if __name__ == "__main__":
    main()
