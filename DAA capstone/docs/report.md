# Mini-Courier Planner - Final Report

Course: Design & Analysis of Algorithms (ETCCDA302)
Name: ____________  Roll No: ____________

## 1. Introduction

This project plans one delivery trip for a courier van. It takes a list of parcels and a map
of delivery points and produces (a) the set of parcels to load and (b) the order in which to
visit the delivery points. Design details are in `design.md`.

## 2. Implementation summary

| Phase | What was done | Where |
|-------|---------------|-------|
| 1 | Problem design, data formats, algorithm choice | `docs/design.md` |
| 2 | Merge sort of parcels, 0/1 knapsack DP | `courier/sorting.py`, `courier/knapsack.py` |
| 3 | Graph loading, Dijkstra, nearest-neighbour route | `courier/graph.py`, `dijkstra.py`, `tsp.py` |
| 4 | Test cases and runtime benchmarks | `tests/`, `benchmark.py` |
| 5 | This report, screenshots, README | `docs/`, `screenshots/` |

## 3. Results on the sample dataset

Input: 12 parcels, 9 locations, van capacity 20 kg
(`data/parcels_small.csv`, `data/graph_small.csv`).

**Sorted parcels (deadline, then priority)**: P5, P2, P1, P9, P3, P12, P7, P11, P4, P6, P8, P10

**Knapsack** - parcels loaded: P5, P2, P3, P12, P7

| Parcel | Destination | Weight | Value |
|--------|-------------|--------|-------|
| P5 | GolfCourse | 4 | 70 |
| P2 | CyberHub | 3 | 40 |
| P3 | MGRoad | 8 | 90 |
| P12 | Sohna | 3 | 35 |
| P7 | Udyog | 2 | 30 |
| Total | | 20 | 265 |

The van is exactly full (20/20 kg) with total priority 265. The unit tests check the DP
answer against brute force on random inputs.

**Route**: `Depot -> CyberHub -> MGRoad -> GolfCourse -> Sohna -> Udyog -> Depot`
Total distance = **45.0 km**.
The full road path is `Depot, CyberHub, MGRoad, GolfCourse, Sohna, Udyog, Sohna, Sector14, Depot`.
The return from Udyog goes through Sohna and Sector14 because there is no direct road
Udyog-Depot; that is where Dijkstra is useful.

**Larger dataset** (500 parcels, 200 nodes, 599 edges, capacity 100 kg): 56 parcels loaded
(priority 3979), route of 690.0 km (48 stops + return to depot). Output is in `results/outputs/large_run.txt`.

DP table for the first few rows is printed with `python main.py --show-dp` (see
`screenshots/01_small_run.png`). For example, after considering P5 and P2 the table gives
70 for capacity 4-6 and 110 from capacity 7 (P5 + P2 together weigh 7).

## 4. Complexity

| Part | Time | Space |
|------|------|-------|
| Merge sort | O(n log n) all cases | O(n) |
| Insertion sort | O(n^2) worst/average, O(n) best | O(1) |
| Quick sort (random pivot) | O(n log n) expected, O(n^2) worst | O(log n) |
| 0/1 Knapsack | O(n * W) | O(n * W) (full table, needed to trace back chosen parcels) |
| Dijkstra (heap) | O((V + E) log V) | O(V) |
| Nearest neighbour (k stops) | k+1 Dijkstra runs = O(k (V + E) log V) | O(V) |

n = parcels, W = capacity, V/E = nodes/edges of the graph, k = stops.
Knapsack is *pseudo-polynomial*: it depends on the value of W, not only on the input length.

## 5. Performance testing (Phase 4)

`python benchmark.py` times each step on random data (best of 3 runs). Full numbers are in
`results/outputs/benchmark_output.txt`.

### Sorting (ms)

| n | Insertion | Merge | Quick |
|---|-----------|-------|-------|
| 100 | 0.52 | 0.20 | 0.15 |
| 500 | 12.46 | 1.23 | 0.62 |
| 1000 | 56.94 | 3.12 | 1.49 |
| 2000 | 160.40 | 4.31 | 3.29 |
| 4000 | 621.84 | 8.28 | 6.55 |

![sorting](../results/charts/sorting.png)

Insertion sort grows quadratically (doubling n from 2000 to 4000 gives about 4x time), while merge
and quick sort grow close to n log n. Quick sort was slightly faster than merge sort in the tests
(no extra lists are created) but merge sort is used in the planner because it is stable and its
worst case is guaranteed.

### Knapsack (ms)

| n (W = 200) | time | | W (n = 200) | time |
|---|---|---|---|---|
| 50 | 0.93 | | 50 | 0.91 |
| 200 | 3.74 | | 200 | 3.67 |
| 800 | 15.96 | | 800 | 18.36 |

![knapsack n](../results/charts/knapsack_n.png)
![knapsack capacity](../results/charts/knapsack_capacity.png)

Time doubles when either n or W doubles, which matches O(n * W).

### Graph algorithms (ms)

| V | Dijkstra | NN route (30 stops) |
|---|----------|--------------------|
| 100 | 0.09 | 2.85 |
| 400 | 0.40 | 13.14 |
| 1600 | 2.04 | 67.37 |

![graph](../results/charts/graph.png)
![tsp stops](../results/charts/tsp_stops.png)

Dijkstra grows slightly faster than linear (edges are about 3V here, plus the log factor). The route
step costs about k times one Dijkstra, and the second chart shows it grows linearly with the number of stops k
for a fixed graph.

### Whole pipeline

![pipeline](../results/charts/pipeline.png)

For the small and medium datasets the knapsack and the routing take most of the time; sorting is
always the cheapest step.

## 6. Correctness checks

`python -m pytest tests` runs 10 tests (all pass, see `results/outputs/test_output.txt`):

- all three sorts give the same result as Python's `sorted`; empty and single-element lists work
- merge sort is stable; parcel order is deadline first, then higher value first
- knapsack value equals brute-force answer on 30 random cases; weight never exceeds capacity; capacity 0 works
- Dijkstra gives correct distances/paths on a hand-made graph and returns infinity / empty path for unreachable nodes
- nearest-neighbour route starts and ends at the depot with the correct total
- full pipeline on the sample data gives value 265 and a valid route

## 7. Possible improvements

- **Knapsack space**: keep only the last row of the table (O(W) space) if we only need the value, or
  a divide-and-conquer trace-back when the chosen items are needed too.
- **Routing**: run Dijkstra once per stop and cache the distances (all-pairs among stops),
  then improve the NN tour with 2-opt. Nearest neighbour can be well above the optimal length.
- **Multiple trips**: repeat the plan with the left-behind parcels, using deadlines to decide the order of trips.
- **Deadlines in routing**: right now deadlines only affect the sort order. A better model would
  reject routes that arrive after a parcel's deadline.
- **Volume and multiple vans**: turn it into a multi-constraint / vehicle-routing problem.

## 8. Limitations

- Nearest neighbour is only an approximation; the route found is not guaranteed to be the shortest.
- Weights must be integers for the DP table.
- Timings depend on the machine and Python; the trend matters more than the exact numbers.

## 9. Conclusion

All four algorithm families from the lab assessments were combined in one working pipeline.
The experiments agree with the theory: insertion sort is quadratic, the knapsack grows with n*W,
and Dijkstra and the nearest-neighbour route scale well for the road-network sizes tested.

## 10. Screenshots

- `screenshots/01_small_run.png` - sample run with DP table
- `screenshots/02_large_run.png` - 500 parcels / 200 nodes
- `screenshots/03_tests.png` - tests passing
- `screenshots/04_benchmark.png` - benchmark output
