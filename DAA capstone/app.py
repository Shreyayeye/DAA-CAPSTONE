"""Web interface for the Mini-Courier Planner.

    python app.py      then open http://127.0.0.1:5000 in the browser
"""
import math
import os
import tempfile

from flask import Flask, render_template, request

from courier.graph import load_graph
from courier.planner import load_parcels, plan_trip

app = Flask(__name__)

SAMPLES = {
    "small": ("data/parcels_small.csv", "data/graph_small.csv", 20),
    "large": ("data/parcels_large.csv", "data/graph_large.csv", 100),
}
MAX_DRAW_NODES = 30     # bigger graphs are not drawn, it becomes unreadable


def save_upload(file_storage):
    """Save an uploaded file to a temp path so the normal loaders can read it."""
    fd, path = tempfile.mkstemp(suffix=".csv")
    os.close(fd)
    file_storage.save(path)
    return path


def build_drawing(graph, res, depot):
    """Positions nodes on a circle and marks which edges are on the route."""
    nodes = graph.nodes()
    if len(nodes) > MAX_DRAW_NODES:
        return None

    nodes.remove(depot)
    nodes.insert(0, depot)
    cx, cy, r = 300, 260, 200
    pos = {}
    for i, n in enumerate(nodes):
        angle = 2 * math.pi * i / len(nodes) - math.pi / 2
        pos[n] = (round(cx + r * math.cos(angle)), round(cy + r * math.sin(angle)))

    route_edges = set()
    path = res["full_path"]
    for a, b in zip(path, path[1:]):
        route_edges.add(frozenset((a, b)))

    edges = []
    seen = set()
    for u in graph.adj:
        for v, w in graph.adj[u]:
            key = frozenset((u, v))
            if key in seen:
                continue
            seen.add(key)
            edges.append({"a": pos[u], "b": pos[v], "w": w,
                          "mid": ((pos[u][0] + pos[v][0]) // 2, (pos[u][1] + pos[v][1]) // 2),
                          "on_route": key in route_edges})

    stops = set(res["order"])
    node_list = [{"name": n, "x": pos[n][0], "y": pos[n][1],
                  "is_depot": n == depot, "is_stop": n in stops and n != depot}
                 for n in nodes]
    return {"nodes": node_list, "edges": edges}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/plan", methods=["POST"])
def plan():
    source = request.form.get("source", "small")
    depot = request.form.get("depot", "Depot").strip() or "Depot"
    temp_files = []

    try:
        cap_text = request.form.get("capacity", "").strip()
        capacity = int(cap_text) if cap_text else None
        if capacity is not None and capacity < 0:
            raise ValueError("capacity cannot be negative")

        if source == "upload":
            pf = request.files.get("parcels_file")
            gf = request.files.get("graph_file")
            if not pf or not gf or pf.filename == "" or gf.filename == "":
                raise ValueError("please choose both a parcels CSV and a graph CSV")
            if capacity is None:
                raise ValueError("please enter the van capacity for uploaded data")
            parcels_path, graph_path = save_upload(pf), save_upload(gf)
            temp_files = [parcels_path, graph_path]
        else:
            parcels_path, graph_path, default_cap = SAMPLES[source]
            if capacity is None:
                capacity = default_cap

        parcels = load_parcels(parcels_path)
        graph = load_graph(graph_path)

        if depot not in graph.adj:
            raise ValueError(f"depot '{depot}' is not in the graph")
        unknown = {p.dest for p in parcels if p.dest not in graph.adj}
        if unknown:
            raise ValueError("parcel destinations not found in graph: "
                             + ", ".join(sorted(unknown)[:5]))

        res = plan_trip(parcels, graph, capacity, depot)
    except (ValueError, KeyError) as e:
        return render_template("index.html", error=f"Could not plan trip: {e}"), 400
    finally:
        for f in temp_files:
            os.remove(f)

    show_all = len(parcels) <= 30
    return render_template(
        "result.html",
        res=res,
        n_parcels=len(parcels),
        n_nodes=len(graph.nodes()),
        n_edges=graph.num_edges(),
        capacity=capacity,
        load=sum(p.weight for p in res["chosen"]),
        show_all=show_all,
        drawing=build_drawing(graph, res, depot),
        timings={k: round(v * 1000, 3) for k, v in res["timings"].items()},
    )


@app.route("/benchmarks")
def benchmarks():
    charts = [
        ("sorting.png", "Sorting: insertion vs merge vs quick"),
        ("knapsack_n.png", "Knapsack vs number of parcels"),
        ("knapsack_capacity.png", "Knapsack vs capacity"),
        ("graph.png", "Dijkstra and nearest-neighbour vs nodes"),
        ("tsp_stops.png", "Nearest-neighbour vs number of stops"),
        ("pipeline.png", "Full pipeline, time per step"),
    ]
    return render_template("benchmarks.html", charts=charts)


if __name__ == "__main__":
    app.run(debug=True)
