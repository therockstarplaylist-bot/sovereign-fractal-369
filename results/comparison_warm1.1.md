# Baseline vs gated (30 seeds, 180 steps max, module cap 20000, warm_cubes=1.1)

| metric (mean over seeds) | baseline | gated |
|---|---|---|
| final_modules | 437.60726 | 437.78213 |
| stability_mean | 0.60212 | 0.60683 |
| stability_stdev | 0.0269 | 0.05604 |
| stability_min | 0.55105 | 0.55303 |
| breach_fraction | 0.49444 | 0.57685 |
| rate_changes | 178.5 | 20.0 |
| rate_stdev | 0.00054 | 0.00199 |
| convergence_events | 20.0 | 20.0 |
| terminal_latched_runs (sum) | 30 | 30 |
| stopped_by_module_cap (sum) | 0 | 0 |
| audit_mismatches (sum) | 0 | 0 |
| convergence intervals seen | [9] | [9] |
