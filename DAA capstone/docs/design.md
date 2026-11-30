# Phase 1 - Courier Problem Design and Planning

## 1. Problem

A courier van leaves the depot with a limited load capacity. There are more parcels waiting
than the van can carry. We need to:

1. decide which parcels to take (maximise importance, not exceed capacity),
2. find the shortest distances between delivery points,
3. decide the order of visiting the delivery points and return to the depot.

## 2. Data design

**Parcel**

| Attribute | Meaning |
|-----------|---------|
| id | parcel number |
| dest | delivery point (a node in the graph) |
| weight | kg (integer, needed for the knapsack table) |
| value | priority score (higher = more important) |
| deadline | hours from dispatch |

**Graph** - delivery points are nodes, roads are undirected weighted edges (distance in km).
Stored as an adjacency list (`dict: node -> [(neighbour, weight)]`) because road maps are
sparse (E is much smaller than V^2). Node `Depot` is the start and end.

Both are read from CSV files (see `data/`).

## 3. Algorithm selection

| Task | Chosen | Why |
|------|--------|-----|
| Sort parcels | Merge sort | O(n log n) always, stable (equal-key parcels keep input order). Insertion sort and quick sort are implemented only for comparison. |
| Pick parcels | 0/1 Knapsack DP | A parcel is taken whole or not at all. Greedy by value/weight can fail, DP is exact. |
| Shortest paths | Dijkstra + min-heap | All distances are positive, so Dijkstra works. Heap gives O((V+E) log V). |
| Delivery order | Nearest neighbour | Exact TSP is NP-hard (O(k!) or O(k^2 2^k)). NN is O(k^2) and gives a reasonable tour. |

## 4. How the parts work together

```
 parcels.csv                graph.csv
     |                          |
     v                          |
 [Merge sort]                   |
 deadline asc, value desc       |
     |                          |
     v                          |
 [0/1 Knapsack]                 |
 capacity = van limit           |
     |                          |
 chosen parcels                 |
     |                          |
 set of destinations            |
     |                          v
     +------------>  [Nearest neighbour TSP]
                       - at each step run Dijkstra from the current stop
                       - go to the closest unvisited destination
                       - finally return to Depot
                               |
                               v
              stop order, full path, total km, step timings
```

## 5. Route planning logic

1. `current = Depot`, `unvisited = destinations of chosen parcels`
2. Run Dijkstra from `current`.
3. Pick the unvisited stop with the smallest distance, add that distance to the total, add the
   shortest path (through intermediate nodes) to the full route.
4. Repeat until `unvisited` is empty.
5. Run Dijkstra from the last stop back to `Depot`.

Using Dijkstra distances (not just direct edges) means two stops do not need a direct road
between them.

## 6. Assumptions

- One van, one trip (parcels not loaded stay for the next trip).
- Capacity is only about weight (no volume).
- Roads are two-way and the graph is connected.
- Sorting decides the order in which parcels are listed and fed to the knapsack. The knapsack itself
  maximises the total priority value, so deadline urgency should be encoded in `value`.
