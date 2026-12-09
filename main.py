#!/usr/bin/env python3
"""0/1 Knapsack Blitz: exact solver, fastest-first.

Reads the single batch file from /input/<id>.in (the only file in /input) and writes
one answer per case to /output/<id>.out. Pure stdlib, no network, no stdin/stdout.

Per case the solver picks the cheapest exact method the case's bounds allow:
  * every usable item fits  -> take all (sum of values)
  * DP over capacities       -> when n * (W + 1) is small
  * DP over values           -> when n * (V + 1) is small
  * meet in the middle       -> when n <= 30
Usable = weight <= W; value-0 items never help and are dropped. The DP loops use the
slice trick (both right-hand slices are snapshots of the pre-update row), so each item
is used at most once, and the inner work runs in list comprehensions, not Python loops.
"""
import os
import sys
from bisect import bisect_right

INF = 10 ** 30


def solve_capacity(items, W):
    """items: list of (weight, value), all weights <= W, values > 0. Max value, weight <= W."""
    dp = [0] * (W + 1)
    for wi, vi in items:
        # snapshots: dp[wi:] and dp[:W+1-wi] are copies of the old row, so each item is
        # used at most once even though we write back into dp.
        dp[wi:] = [a if a >= b + vi else b + vi for a, b in zip(dp[wi:], dp[: W + 1 - wi])]
    return dp[W]


def solve_value(items, W, V):
    """DP over values: dp[v] = min weight to reach value v. Answer is the largest v with
    dp[v] <= W. items: (weight, value), values > 0, V = total value."""
    lim = W + 1  # anything above W is "unreachable" for our purposes
    dp = [lim] * (V + 1)
    dp[0] = 0
    for wi, vi in items:
        dp[vi:] = [a if a <= b + wi else b + wi for a, b in zip(dp[vi:], dp[: V + 1 - vi])]
    v = V
    while v > 0 and dp[v] > W:
        v -= 1
    return v


def solve_mitm(items, W):
    """Meet in the middle for n <= 30. Enumerate both halves, keep the Pareto frontier
    of the right half by weight, binary-search the best partner for each left subset."""
    n = len(items)
    half = n // 2
    left = items[:half]
    right = items[half:]
    L = [(0, 0)]
    for wi, vi in left:
        L += [(w + wi, v + vi) for w, v in L if w + wi <= W]
    R = [(0, 0)]
    for wi, vi in right:
        R += [(w + wi, v + vi) for w, v in R if w + wi <= W]
    R.sort()
    Rw = []
    Rv = []
    best = -1
    for w, v in R:
        if v > best:
            best = v
            Rw.append(w)
            Rv.append(v)
    ans = 0
    for w, v in L:
        i = bisect_right(Rw, W - w) - 1
        if i >= 0:
            tot = v + Rv[i]
            if tot > ans:
                ans = tot
    return ans


def solve_frontier(items, W):
    """Pareto-frontier DP: correct for any case, memory bounded by the number of
    Pareto-optimal (weight, value) pairs. Only a fallback for inputs that meet none
    of the four bounds (the competition guarantees at least one holds); it keeps the
    program from ever allocating a giant DP array."""
    frontier = [(0, 0)]  # (weight, value), increasing weight, strictly increasing value
    for wi, vi in items:
        cand = []
        for w, v in frontier:
            nw = w + wi
            if nw <= W:
                cand.append((nw, v + vi))
        merged = []
        i = j = 0
        # merge two sorted-by-weight lists, keeping the best value per weight
        while i < len(frontier) or j < len(cand):
            if j >= len(cand) or (i < len(frontier) and frontier[i][0] <= cand[j][0]):
                pair = frontier[i]
                i += 1
            else:
                pair = cand[j]
                j += 1
            if merged and merged[-1][0] == pair[0]:
                if pair[1] > merged[-1][1]:
                    merged[-1] = pair
            else:
                merged.append(pair)
        # drop dominated pairs (value not strictly increasing with weight)
        frontier = []
        best = -1
        for w, v in merged:
            if v > best:
                best = v
                frontier.append((w, v))
    return frontier[-1][1] if frontier else 0


def solve_case(items, W):
    """items: raw (weight, value) pairs for one case. Returns the exact max value."""
    usable = []
    total_w = 0
    total_v = 0
    for w, v in items:
        if w <= W and v > 0:
            usable.append((w, v))
            total_w += w
            total_v += v
    n = len(usable)
    if n == 0 or W == 0:
        return 0
    # Many items, tiny capacity: for each weight only the top W//w values can ever
    # be used (any feasible set holds at most W//w items of that weight, and among
    # equal weights the highest values dominate). This turns e.g. 20,000 items at
    # W=60 into a few hundred before the DP runs.
    if W <= 500 and n >= 5 * W:
        groups = {}
        for w, v in usable:
            groups.setdefault(w, []).append(v)
        kept = []
        for w, vals in groups.items():
            k = W // w
            if k >= len(vals):
                kept.extend((w, v) for v in vals)
            elif k == 1:
                kept.append((w, max(vals)))
            else:
                vals.sort(reverse=True)
                kept.extend((w, v) for v in vals[:k])
        usable = kept
        n = len(usable)
        total_w = 0
        total_v = 0
        for w, v in usable:
            total_w += w
            total_v += v
    if total_w <= W:
        return total_v
    if n == 1:
        return usable[0][1]
    if n == 2:
        w0, v0 = usable[0]
        w1, v1 = usable[1]
        best = v0 if v0 > v1 else v1
        if w0 + w1 <= W and v0 + v1 > best:
            best = v0 + v1
        return best
    work_w = n * (W + 1)
    work_v = n * (total_v + 1)
    # Meet in the middle costs about 2^(n/2) subset builds per half plus a sort;
    # price it in the same "cells" units so the cheapest method wins.
    work_m = (1 << (n // 2 + 2)) if n <= 30 else 1 << 62
    if work_w <= 2_000_000 and work_w <= work_v and work_w <= work_m:
        return solve_capacity(usable, W)
    if work_v <= 2_000_000 and work_v <= work_m:
        return solve_value(usable, W, total_v)
    if n <= 30:
        return solve_mitm(usable, W)
    return solve_frontier(usable, W)


def main(argv):
    if len(argv) >= 3:
        in_path = argv[1]
        out_path = argv[2]
    else:
        in_path = None
        for name in os.listdir("/input"):
            if name.endswith(".in"):
                in_path = "/input/" + name
                break
        if in_path is None:
            return 1
        base = os.path.basename(in_path)
        out_id = base[:-3] if base.endswith(".in") else base
        out_path = "/output/" + out_id + ".out"
    with open(in_path, "rb") as fh:
        data = fh.read()
    nums = list(map(int, data.split()))
    if not nums:
        open(out_path, "w").write("")
        return 0
    t = nums[0]
    idx = 1
    out_lines = []
    append = out_lines.append
    for _ in range(t):
        n = nums[idx]
        W = nums[idx + 1]
        idx += 2
        items = []
        for _ in range(n):
            items.append((nums[idx], nums[idx + 1]))
            idx += 2
        append(str(solve_case(items, W)))
    out_dir = os.path.dirname(out_path)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(out_path, "w") as fh:
        fh.write("\n".join(out_lines))
        if out_lines:
            fh.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
