"""Nearest-neighbour approximation for the delivery order (TSP).

Finding the exact best tour is NP-hard, so from the current stop we just
go to the closest stop that has not been visited yet. It is fast, O(k^2)
for k stops, but not optimal (no guarantee better than a log factor).
"""
from courier.dijkstra import dijkstra, get_path


def nearest_neighbor_route(graph, depot, stops):
    stops = set(stops)
    stops.discard(depot)

    order = [depot]
    full_path = [depot]
    total = 0.0
    current = depot

    while stops:
        dist, prev = dijkstra(graph, current)
        nxt = min(stops, key=lambda s: dist[s])
        if dist[nxt] == float("inf"):
            raise ValueError(f"{nxt} is not reachable from {current}")

        total += dist[nxt]
        full_path += get_path(prev, current, nxt)[1:]
        order.append(nxt)
        stops.remove(nxt)
        current = nxt

    # go back to the depot at the end
    dist, prev = dijkstra(graph, current)
    total += dist[depot]
    full_path += get_path(prev, current, depot)[1:]
    order.append(depot)

    return order, total, full_path
