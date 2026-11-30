"""Graph of delivery points. Undirected, weighted (weight = distance in km)."""
import csv


class Graph:
    def __init__(self):
        self.adj = {}   # node -> list of (neighbour, weight)

    def add_edge(self, u, v, w):
        self.adj.setdefault(u, []).append((v, w))
        self.adj.setdefault(v, []).append((u, w))

    def nodes(self):
        return list(self.adj.keys())

    def num_edges(self):
        return sum(len(v) for v in self.adj.values()) // 2


def load_graph(path):
    g = Graph()
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            g.add_edge(row["from"].strip(), row["to"].strip(), float(row["distance_km"]))
    return g
