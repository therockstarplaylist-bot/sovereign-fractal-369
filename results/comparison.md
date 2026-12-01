# Baseline vs gated (30 seeds, 180 steps max, module cap 20000, warm_cubes=None)

| metric (mean over seeds) | baseline | gated |
|---|---|---|
| final_modules | 59.9908 | 63.0646 |
| stability_mean | 0.91113 | 0.90317 |
| stability_stdev | 0.02025 | 0.03191 |
| stability_min | 0.79514 | 0.77062 |
| breach_fraction | 0.0 | 0.0 |
| rate_changes | 2.0 | 3.0 |
| rate_stdev | 0.00014 | 0.00089 |
| convergence_events | 20.0 | 20.0 |
| terminal_latched_runs (sum) | 0 | 0 |
| stopped_by_module_cap (sum) | 0 | 0 |
| audit_mismatches (sum) | 0 | 0 |
| convergence intervals seen | [9] | [9] |
