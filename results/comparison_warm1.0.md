# Baseline vs gated (30 seeds, 180 steps max, module cap 20000, warm_cubes=1.0)

| metric (mean over seeds) | baseline | gated |
|---|---|---|
| final_modules | 231.36176 | 218.01038 |
| stability_mean | 0.70144 | 0.71141 |
| stability_stdev | 0.0221 | 0.03324 |
| stability_min | 0.64309 | 0.64869 |
| breach_fraction | 0.00019 | 0.0 |
| rate_changes | 178.36667 | 19.96667 |
| rate_stdev | 0.00034 | 0.00097 |
| convergence_events | 20.0 | 20.0 |
| terminal_latched_runs (sum) | 1 | 0 |
| stopped_by_module_cap (sum) | 0 | 0 |
| audit_mismatches (sum) | 0 | 0 |
| convergence intervals seen | [9] | [9] |
