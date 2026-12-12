# The test setups

The name says CPU per copy (millicores), gunicorn workers per copy, and the most copies of each group. `c500-w1-m3` is
the same as `../base`, which is what normally runs. The table has the first six setups; the ones made for later tests
follow further below.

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

The `pc250-` setups also make the pvp and the command copies smaller (250 millicores, still at most 3 copies each).
That frees 1.5 CPU at the most copies, and the village group gets it:

| | village copy | village copies at most | village CPU at most |
|---|---|---|---|
| `pc250-village-c1000-m3` | 1000 millicores | 3 | 3 (nothing given back, to see what the smaller copies cost) |
| `pc250-village-c1500-m3` | 1500 millicores | 3 | 4.5 |
| `pc250-village-c500-m9` | 500 millicores | 9 | 4.5 |
| `pc250-village-c1000-m4` | 1000 millicores | 4 | 4 |

The last two have the same CPU in all, so they compare more copies with bigger copies. They need `node_max = 6`.

Test 5 showed that the command group needs its 500 millicores, while pvp does well with 250. The `p250-` setup makes only the
pvp copies smaller; command stays as in `../base`:

| | village copy | village copies at most | village CPU at most |
|---|---|---|---|
| `p250-village-c1000-m4` | 1000 millicores | 4 | 4 (7.75 CPU in all at the most copies, against 7.0 for `pc250-village-c1000-m4`) |

It differs from `pc250-village-c1000-m4` only in the command copies (500 instead of 250 millicores). It needs `node_max = 6`.

Tests 8 and 9 use three more setups, all built on `p250-village-c1000-m4`:

| | What it changes |
|---|---|
| `p250-village-c1000-n4` | the village group has 4 copies from the start and never more or fewer |
| `p250-village-c1000-n8` | the same with 8 copies; needs more than six nodes, which our account does not allow |
| `p250-village-c1000-n2` | the same with 2 copies |
| `p250-village-c1000-m4-cm6` | the command group may grow to 6 copies instead of 3 |
| `p250-village-c1000-m4-conn` | every server process may hold 10,000 open connections instead of 1,000 (test 9b) |

The two `-n` setups are for measuring only: copies that are always there are against our rule.

`village-c1000-m4` is `p250-village-c1000-m4` with the pvp copies back at 500 millicores (test 9c).
