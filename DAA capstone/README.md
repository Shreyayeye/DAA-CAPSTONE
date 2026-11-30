# Mini-Courier Planner

Capstone assignment for **Design & Analysis of Algorithms (ETCCDA302)**, B.Tech CSE,
K.R. Mangalam University.

Name: ____________  Roll No: ____________  Faculty: Dr. Shweta Agarwal

Given a list of parcels and a map of delivery points, the program decides which parcels
go on the van, and in what order to visit the delivery points.

| Step | Problem | Algorithm | File |
|------|---------|-----------|------|
| 1 | Parcel prioritisation | Merge sort (insertion & quick sort used for comparison) | `courier/sorting.py` |
| 2 | Which parcels fit in the van | 0/1 Knapsack (Dynamic Programming) | `courier/knapsack.py` |
| 3 | Shortest distance between two points | Dijkstra (min-heap) | `courier/dijkstra.py` |
| 4 | Order of delivery stops | Nearest-neighbour TSP approximation | `courier/tsp.py` |

## Project structure

```
mini-courier-planner/
├── main.py                 # run the planner in the terminal
├── app.py                  # run the planner in the browser (Flask)
├── benchmark.py            # runtime tests + charts (Phase 4)
├── generate_data.py        # makes large random datasets
├── requirements.txt
├── courier/                # all the algorithms
│   ├── models.py           # Parcel class
│   ├── sorting.py
│   ├── knapsack.py
│   ├── graph.py            # graph class + CSV loader
│   ├── dijkstra.py
│   ├── tsp.py
│   └── planner.py          # joins everything together
├── data/
│   ├── parcels_small.csv   # 12 parcels (for tracing by hand)
│   ├── graph_small.csv    # 9 locations
│   ├── parcels_large.csv   # 500 parcels
│   └── graph_large.csv     # 200 nodes
├── templates/              # HTML pages for the web interface
├── static/                 # CSS + copies of the runtime charts
├── tests/test_algorithms.py
├── docs/
│   ├── design.md           # Phase 1 - problem design
│   └── report.md           # Phase 5 - final report
├── results/
│   ├── charts/             # runtime graphs
│   └── outputs/            # saved program output
└── screenshots/
```

## How to run

Needs Python 3.8+.

```bash
pip install -r requirements.txt     # only needed for benchmark.py and tests

python main.py                      # small sample, capacity 20 kg
python main.py --show-dp            # also prints part of the DP table

# larger dataset
python main.py --parcels data/parcels_large.csv --graph data/graph_large.csv --capacity 100

python generate_data.py 300 1000    # regenerate large data (nodes, parcels)
python -m pytest tests              # run test cases
python benchmark.py                 # runtime comparison, saves charts in results/charts/
```

## Run in the browser

```bash
pip install -r requirements.txt
python app.py
```

Then open http://127.0.0.1:5000 in the browser (in VS Code, Ctrl+click the link shown in the terminal).
Pick the small or large sample, or upload your own parcels and graph CSV files, set the capacity and
press **Plan trip**. The result page shows the sorted parcels, loaded parcels, route, a drawing of the
map (for graphs up to 30 nodes) and the time of each step. The **Runtime charts** page shows the benchmark graphs.
Stop the server with Ctrl+C. If you re-run `benchmark.py`, copy `results/charts/` to `static/charts/` to refresh the web page.

Options for `main.py`: `--parcels`, `--graph`, `--capacity`, `--depot`, `--show-dp`.

## Input format

`parcels.csv`: `id,dest,weight,value,deadline` (weight in kg, deadline in hours, value = priority score)

`graph.csv`: `from,to,distance_km` (undirected edges). The start/end point is the node called `Depot`.

## Sample output (small dataset)

```
Knapsack - parcels loaded: P5, P2, P3, P12, P7   (20/20 kg, priority 265)
stop order : Depot -> CyberHub -> MGRoad -> GolfCourse -> Sohna -> Udyog -> Depot
total distance : 45.0 km
```

More in `results/outputs/` and `screenshots/`. The full explanation, complexity analysis and
runtime charts are in `docs/report.md`.
