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
