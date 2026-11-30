"""Makes bigger random datasets for testing (Phase 4).

    python generate_data.py            # writes data/parcels_large.csv + graph_large.csv
"""
import csv
import random
import sys


def make_graph(num_nodes, extra_edges, seed=1):
    """Connected random graph: a random spanning tree + some extra edges."""
    rnd = random.Random(seed)
    nodes = ["Depot"] + [f"N{i}" for i in range(1, num_nodes)]
    edges = {}

    # spanning tree first so the graph is always connected
    for i in range(1, num_nodes):
        j = rnd.randint(0, i - 1)
        edges[(nodes[j], nodes[i])] = rnd.randint(1, 20)

    # extra random edges
    tries = 0
    while len(edges) < num_nodes - 1 + extra_edges and tries < extra_edges * 10:
        a, b = rnd.sample(nodes, 2)
        if (a, b) not in edges and (b, a) not in edges:
            edges[(a, b)] = rnd.randint(1, 20)
        tries += 1
    return nodes, edges


def make_parcels(num_parcels, nodes, seed=2):
    rnd = random.Random(seed)
    rows = []
    for i in range(1, num_parcels + 1):
        rows.append((i, rnd.choice(nodes[1:]), rnd.randint(1, 15),
                     rnd.randint(10, 100), rnd.randint(1, 24)))
    return rows


def write_graph(path, edges):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["from", "to", "distance_km"])
        for (a, b), d in edges.items():
            w.writerow([a, b, d])


def write_parcels(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "dest", "weight", "value", "deadline"])
        w.writerows(rows)


if __name__ == "__main__":
    n_nodes = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    n_parcels = int(sys.argv[2]) if len(sys.argv) > 2 else 500
    nodes, edges = make_graph(n_nodes, n_nodes * 2)
    write_graph("data/graph_large.csv", edges)
    write_parcels("data/parcels_large.csv", make_parcels(n_parcels, nodes))
    print(f"wrote data/graph_large.csv ({n_nodes} nodes, {len(edges)} edges)")
    print(f"wrote data/parcels_large.csv ({n_parcels} parcels)")
