# Replicated experiments on single server groups

- `PROTOCOL.md`: what was planned before measuring, and every change to the plan.
- `RESULTS.md`: the results, with confidence intervals and what was not tested.
- `results/`: raw data (every request, CPU samples once a second), gzipped.

Recompute the tables from the raw data (Python with numpy and scipy):

```
for d in results/e2/rep*; do python analyze.py $d; done
python summary_e2.py
python summary_more.py aa      # also e2b, e3, e3f, after analyze.py on their folders
```

To measure again: a node pool `exp` (e2-standard-2, taint and label `exp=1`), the Locust VM (`locust_enabled = true`),
the sampler pod (`mk_sampler.py`, ConfigMap `exp-sampler-code` from `sampler.py`), then per block
`block.sh start DIR`, `block.sh wait`, `block.sh collect DIR`. `ENV_FILE` must point to a shell file that sets
`GCLOUD`, `S` (a folder with the kubeconfig `kc`), `CLOUDSDK_CORE_PROJECT` and a `mask` function. The node name in the
`plan_*.py` files has to be changed. Remove the node pool and the VM afterwards.

Not done yet: the whole system behind the load balancer with autoscaling (E6), and the hang with replicates (E5).
