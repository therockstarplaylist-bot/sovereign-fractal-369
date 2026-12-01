# Sovereign Fractal 3-6-9

An instrumented, runnable study of Brandon's **SovereignFractalAGI** toy architecture: a growth loop
governed by a **TeslaRhythmicClock** (a 3-6-9 tick schedule), a **mirror reflection** log, an
**ItandisController** observer, and a simulated **bio-tone stability** signal.

* Pure Python 3 (tested on 3.13), standard library only. No build step. No network.
* Original code is preserved untouched in [`source/`](source/PROVENANCE.md).
* `experiment.py` imports those classes, observes them, and logs convergence events, intervals and stability.
* [`ANALYSIS.md`](ANALYSIS.md) explains why a rhythmic governor is architecturally interesting (inspectable
  interlock vs open-loop recursive self-improvement) and adds cited ultradian-rhythm notes.

> **Reading guide.** Everything marked **[source]** is read directly from `source/bestreal.py`.
> Everything marked **[inferred]** is my interpretation of intent. Everything marked **[extension]**
> is new code in `experiment.py`, not in Brandon's files. The names "Vespertine-7" and "Triangulated Duality"
> come from comments and docstrings in the source; I found no written specification of them in the files I read.

## Quick start

```bash
python experiment.py                          # 180 steps, seed 42, the source exactly as written
python experiment.py --mode gated             # [extension] rate only changes on convergence steps
python experiment.py --warm-cubes 1.1         # [extension] a regime where the stability signal actually breaches
python experiment.py --compare --seeds 30     # baseline vs gated over 30 seeds -> results/comparison.md
python experiment.py --echo --cycles 20       # also echo the source's own per-step print lines
```

Flags: `--cycles` (hard cap 5000), `--seed`, `--mode {baseline,gated}`, `--out DIR`, `--max-modules N`
(stop early; default 20000, bounds memory), `--initial-fragments`, `--warm-cubes LEVEL`, `--compare`, `--seeds`, `--echo`.

Outputs per run, in `results/` (or `--out`): `steps_*.jsonl` (one record per step), `convergence_*.csv`
(one row per 9-tick event with the interval since the previous event and window stability stats),
`summary_*.json` (metrics and audit result). A printed summary goes to the console.

## Architecture

All five parts below live in `source/bestreal.py`, which is the only variant that actually calls the clock and
the controller from `SovereignFractalAGI.step()`. Line numbers refer to that file.

### 1. VespertineCube (lines 4-22) **[source]**
A "54-state Rubik's Cube brain blueprint": `states = list(range(54))`, a Big-Five `personality` dict, a
9-slot `emotions` vector (all 0.5), `conscience_level`, and three temporal scalars `past = 0.0`,
`present = 0.5`, `future = 1.0`. The engine keeps one cube per whole "module" (`len(cubes) >= int(modules)`).
In this file nothing ever updates a cube's `past/present/future` or personality, so every cube stays at its
defaults. `reset_collision()` shuffles `states` and lowers `conscience_level`, but is never called.
(`source/test5.py` is the variant that does evolve cubes: `evolve_personality`, `update_temporal`.)

### 2. TeslaRhythmicClock: 3-6-9 past / future / convergence (lines 25-45) **[source]**
A counter `cycle_count` incremented on every `tick_tesla_rhythm(phrase)`:

| count | what happens |
|---|---|
| multiple of **3** (3, 6, 9) | append `phrase` to `past_states` (the "Negative Time Cache"; keep last 3) |
| multiple of **6** (only 6, because the counter resets at 9) | append `Target_Compute_Scale_<1-5>` to `future_intents` (the "Positive Time Goals"; keep last 3) |
| **9** | reset the counter to 0 and return `"CONVERGENCE_TRIGGERED"`; otherwise `"TICK_STABLE"` |

So convergence is exactly periodic: one event every 9 steps, independent of the data. The "past" corridor
fires 3 times and the "future" corridor once per window. The two cache comments come from `source/the_agi_robot.py`.

### 3. Mirror reflection (lines 101-108) **[source]**
`mirror_reflect(step, stability)` writes `"Step N: Growth sustainable"` when `stability > 0.78`, otherwise
`"Step N: Adjust course - stability low"`, into `fact_tree["mirror_reflections"]`. The docstring calls it
"Recursive Mirror Mapping". It is a per-step self-description appended to an audit list. It is not read back by
any other method, so it does not change behaviour.

### 4. ItandisController (lines 48-59) **[source]**
Holds `cycles = {LIVING: True, CONSTRUCTIVE: True, TERMINAL: False}`. `evaluate_observer_moment(hardware_breach)`
returns `"STABLE_OBSERVER"`, or, if `hardware_breach` is true, flips the flags to
`LIVING=False, CONSTRUCTIVE=False, TERMINAL=True` and returns `"COLLISION_DROP_RESET"`. The engine passes
`hardware_breach = (stability < 0.6)`. The flags latch: nothing ever resets them, and nothing reads them
(the "reset" in the return string is a label only). **[inferred]** Intended role: a master observer that can
stop the whole system on a breach.

### 5. Bio-tone stability and the adaptive rate (lines 77-99) **[source]**
`measure_bio_tone_stability(rate)` is a **simulation**: `0.94 - 28*rate + Gauss(0, 0.018)`, clamped to
[0.55, 0.98]. There is no sensor; the "bio-tone" is a made-up decreasing function of the growth rate plus noise.
`adapt_rate` blends it with a cube's temporal balance (`0.3*past + 0.4*present + 0.3*future`) as
`adjusted = (stability + balance) / 2`, then: `> 0.90` multiply the rate by 1.75 (cap 0.025) and the
"cognitive lever" by 1.02; `< 0.72` multiply the rate by 0.55 (floor 0.001) and the lever by 0.95; otherwise
nudge the rate by `(adjusted - 0.85) * 1.2`. This stability-feedback rule is the loop that really controls growth.

### 6. Truth-drift mitigation **[inferred, and partly outside these files]**
"Truth drift" is not a term used in any of the three source files. It appears in Brandon's own words in his
Grok conversations ("truth drifts without anchor"; an 83 Hz heartbeat anchor and an *invariant purge*
against the love / gratitude / non-harm rules, with a SHA-256 soul-rule hash, e.g. in `indefinite.py`).
Within the classes packaged here, the mitigation is the combination of:

1. the **bounded stability band** (rate clamped to 0.001-0.025, stability clamped, lever feedback),
2. the **mirror reflection** log, which makes each step's self-assessment inspectable after the fact, and
3. the **9-tick convergence** schedule, which gives a fixed checkpoint at which state can be reviewed.

Honest limit **[source + measured]**: none of these three feeds back into a decision as written, and the
invariant purge and soul-rule hash are *not* in these classes. `experiment.py` adds a **[extension]**
mirror/ledger audit at every convergence event (stability list vs `fact_tree`, mirror label vs threshold,
cube count vs module count). It reports 0 mismatches in every run, which shows the log is internally
consistent, not that the content is true.

### The engine: SovereignFractalAGI.step() (lines 110-135) **[source]**
Per step: measure stability at the current rate; pick a random cube; `new_rate = adapt_rate(...)`;
`modules *= 1 + new_rate`; grow cubes to match; log to `fact_tree`; `mirror_reflect`;
`tesla_clock.tick_tesla_rhythm`; `itandis.evaluate_observer_moment(stability < 0.6)`; append; print a line.

## What the experiment found (real numbers)

Seed 42, 180 steps, source as written (`results/summary_baseline_seed42.json`):
modules 50.0 -> 60.0, rate pinned at 0.001 (the floor) after 3 steps, stability mean 0.911, 0 breaches,
20 convergence events with interval 9 every time, mirror audit 0/20 mismatches, `cognitive_lever` decays to ~0.0002.

**Why the rate is pinned [source + measured]:** with default cubes the temporal balance is
`0.3*0 + 0.4*0.5 + 0.3*1 = 0.5`, so `adjusted = (stability + 0.5)/2 <= 0.74`. The `> 0.90` growth branch can
never fire, and `< 0.72` fires whenever stability is under 0.94. As written, the engine can only shrink or hold
its rate. The regimes below use `--warm-cubes` **[extension]** to start cubes with higher temporal values so the growth
branch becomes reachable.

Baseline (source as written) vs gated **[extension]**, 30 seeds (1000-1029), 180 steps
(`results/comparison*.md`):

| regime | metric | baseline | gated |
|---|---|---|---|
| as written | rate changes per run | 2.0 | 3.0 |
| as written | stability stdev | 0.0203 | 0.0319 |
| warm 1.0 | rate changes per run | 178.4 | 20.0 |
| warm 1.0 | runs where Itandis latched TERMINAL | 1 of 30 | 0 of 30 |
| warm 1.1 | rate changes per run | 178.5 | 20.0 |
| warm 1.1 | breach fraction of steps | 0.494 | 0.577 |
| warm 1.1 | runs where Itandis latched TERMINAL | 30 of 30 | 30 of 30 |

Gating cuts the number of rate changes by roughly 9x (to one per convergence window) and makes every change land on a
logged checkpoint, but it did **not** improve stability in the over-driven regime: the controller reacts more
slowly, so more steps breach. See [`ANALYSIS.md`](ANALYSIS.md).

## Known issues and fixes

* `SovereignFractalAGI.__init__` calls `random.seed(42)`, which overrides any seed set before construction.
  `experiment.py` re-seeds *after* constructing the engine so `--seed` works. The source file is unchanged.
* Unbounded growth: `modules` grows geometrically and one cube object is allocated per module, so a long run of the
  original would eventually exhaust memory when the rate is high. `experiment.py` bounds this with `--cycles`
  (hard cap 5000) and `--max-modules`. In the as-written regime this never triggers.
* No crash bug was found in `source/bestreal.py` when it is imported and driven by `experiment.py`; no edit was needed.
* `source/the_agi_robot.py` never constructs the clock or controller, and has no `run()`; `source/test5.py` has a
  different parameter set and a longer loop. Neither is used by `experiment.py`.

## Files

| Path | What |
|---|---|
| `README.md`, `ANALYSIS.md` | This document and the interlock / ultradian analysis |
| `experiment.py` | Instrumented runner (stdlib only) |
| `source/` | Brandon's original files, byte-identical, plus `PROVENANCE.md` (Drive ids and hashes) |
| `results/` | Real output of the runs quoted above |
| `build_site.py`, `index.html`, `vercel.json` | Static page: `index.html` is pre-built; `python build_site.py` regenerates it |

## Deploying the page

`index.html` is self-contained (inline CSS, no JS, no external requests). Any static host works; on Vercel, import the
repo as a *new* project with Framework Preset "Other", no build command, output directory `.`.
