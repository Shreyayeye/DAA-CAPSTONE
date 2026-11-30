"""Dijkstra's shortest path using a min-heap. O((V + E) log V)."""
import heapq


def dijkstra(graph, source):
    dist = {node: float("inf") for node in graph.adj}
    prev = {}
    dist[source] = 0
    heap = [(0, source)]

    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue          # stale entry, a shorter path was already found
        for v, w in graph.adj[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                prev[v] = u
                heapq.heappush(heap, (nd, v))

    return dist, prev


def get_path(prev, source, target):
    """Rebuild the path source -> target from the prev map."""
    path = [target]
    while path[-1] != source:
        if path[-1] not in prev:
            return []         # unreachable
        path.append(prev[path[-1]])
    path.reverse()
    return path
