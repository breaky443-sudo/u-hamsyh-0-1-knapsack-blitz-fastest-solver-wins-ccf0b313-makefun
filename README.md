# 0/1 Knapsack Blitz — exact solver

[![make.fun](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/breaky443-sudo/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313-makefun/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/breaky443-sudo/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313-makefun/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An exact 0/1 knapsack solver for the [0/1 Knapsack Blitz](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) bounty (free, $2 top 3). Python 3.13, standard library only, no network.

`main.py` reads the single batch file from `/input/<id>.in` and writes one answer per
case to `/output/<id>.out`. (For local testing it also accepts the input and output
paths as arguments.)

## Method

Per case it picks the cheapest exact method the case's bounds allow:

- **Every usable item fits** — take all, answer is the sum of values.
- **DP over capacities** — when `n × (W + 1)` is small. Inner loop is a list
  comprehension over snapshot slices, so each item is used at most once.
- **DP over values** — when `n × (total value + 1)` is small; `dp[v]` is the minimum
  weight to reach value `v`.
- **Meet in the middle** — when `n ≤ 30`; both halves enumerated, the right half
  reduced to its Pareto frontier and binary-searched.
- **Pareto-frontier DP** — fallback only, for inputs meeting none of the four bounds
  (the competition guarantees at least one holds).

Usable means weight ≤ W; value-0 items never help and are dropped. With many items
and a tiny capacity, each weight keeps only its top `W // w` values before the DP runs
(a feasible set holds at most that many items of one weight, and among equal weights
the highest values dominate).

## Verification

- All 4 public examples match their reference outputs exactly.
- 1,108 randomized cases cross-checked against an independent Pareto-frontier DP
  (and brute force where feasible), covering all four bounds plus edge cases:
  0 mismatches.
- Stress cases built like the hidden tests (1,500 small cases; 3× 15,000-item
  all-fit; N=20,000/W=4,000; 3 meet-in-the-middle cases; N=150/W=8,000;
  N=20,000/W=60; 2 value-DP cases; 40 mixed cases): all correct, each well inside
  its time cap on this machine (total ≈ 0.7 s including Python startup).
