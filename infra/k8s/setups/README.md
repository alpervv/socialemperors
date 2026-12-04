# The six test setups

The name says CPU per copy (millicores), gunicorn workers per copy, and the most copies of each group. `c500-w1-m3` is
the same as `../base`, which is what normally runs.

| | 1 copy at most | 3 copies at most |
|---|---|---|
| 250 millicores | `c250-w1-m1` | `c250-w1-m3`, `c250-w2-m3` |
| 500 millicores | `c500-w1-m1`, `c500-w2-m1` | `c500-w1-m3` |

Each value is compared with the other one twice, in pairs that differ in nothing else:

- CPU per copy: `c250-w1-m1` and `c500-w1-m1`; `c250-w1-m3` and `c500-w1-m3`
- workers per copy: `c500-w1-m1` and `c500-w2-m1`; `c250-w1-m3` and `c250-w2-m3`
- most copies: `c250-w1-m1` and `c250-w1-m3`; `c500-w1-m1` and `c500-w1-m3`

A copy cannot be much bigger than 500 millicores: after GKE's own pods an e2-standard-2 node has room for about 1.4
CPUs, so a copy with a whole CPU would have a node for itself.

## Setups that change the village group only

A run of the whole system (2026-12-03, `c500-w1-m3`) showed that only the village group reaches its CPU limit; command,
config and pvp stayed below 30 %. These setups leave the three other groups as in `../base` and give the village group
more CPU in two ways:

| | village copy | village copies at most | village CPU at most |
|---|---|---|---|
| `village-c500-m3` | 500 millicores | 3 | 1.5 (the same as base) |
| `village-c500-m6` | 500 millicores | 6 | 3 (more copies) |
| `village-c1000-m3` | 1000 millicores | 3 | 3 (bigger copies) |
| `village-c1000-n3` | 1000 millicores | 3, always (no scaling during a run) | 3 |

The last two have the same CPU in all, so they compare more copies with bigger copies. They need `node_max = 6`.
