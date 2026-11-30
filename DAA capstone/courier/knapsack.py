"""0/1 knapsack (dynamic programming) - choose parcels for one trip (Phase 2).

Weight of a parcel = its weight, value = its priority score.
We want the set of parcels with the biggest total value that still fits
in the van's capacity.
"""


def knapsack(parcels, capacity):
    n = len(parcels)

    # dp[i][w] = best value using the first i parcels with capacity w
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        p = parcels[i - 1]
        for w in range(capacity + 1):
            dp[i][w] = dp[i - 1][w]                      # skip parcel i
            if p.weight <= w:
                take = dp[i - 1][w - p.weight] + p.value  # take parcel i
                if take > dp[i][w]:
                    dp[i][w] = take

    # walk back through the table to find which parcels were taken
    chosen = []
    w = capacity
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            chosen.append(parcels[i - 1])
            w -= parcels[i - 1].weight
    chosen.reverse()

    return chosen, dp[n][capacity], dp


def print_dp_table(parcels, dp, capacity, max_rows=8, max_cols=16):
    """Prints the top-left part of the DP table (for the report / demo)."""
    cols = min(capacity + 1, max_cols)
    rows = min(len(parcels) + 1, max_rows)
    print("       " + "".join(f"{w:>4}" for w in range(cols)))
    for i in range(rows):
        label = "none" if i == 0 else f"P{parcels[i - 1].pid}"
        print(f"{label:>6} " + "".join(f"{dp[i][w]:>4}" for w in range(cols)))
