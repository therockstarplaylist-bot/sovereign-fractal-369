# Analysis: why a rhythmic governor is interesting, and what the ultradian analogy does and does not support

Numbers below come from `results/` (seeds 1000-1029 for comparisons, seed 42 for the single runs). Citations are
limited to sources I opened; each has a link. Nothing here is peer-reviewed work of mine: parts 1 and 2 are design
analysis of a toy simulation.

## 1. Inspectable interlock vs open-loop recursive self-improvement

**Open-loop self-improvement** here means a system that changes its own parameters every step, with no
external checkpoint and no record structured for review. Whatever limits it (clamps, a reward signal) is part of the
same code it is changing, so a reviewer can only watch the trajectory.

**An inspectable interlock** is a small, deterministic piece of state that decides *when* self-change is allowed
and writes down that it did. A 3-6-9 counter is about the smallest possible one: a single integer, one event per
9 steps, every event logged with its interval and window stability (`convergence_*.csv`). Anyone can verify it by
reading 20 lines (`tick_tesla_rhythm`, source lines 32-45).

### What the code actually does (important)
* **As written, the clock is telemetry, not an interlock.** `step()` calls `tick_tesla_rhythm` and stores its
  return value in a local variable; nothing reads `past_states`, `future_intents`, or `CONVERGENCE_TRIGGERED`.
  The rate is updated on every step regardless. Measured: 2-3 rate changes per 180-step run when the stability
  rule pins the rate at its floor, about 178 per run when it does not.
* **The Itandis observer latches and then does nothing.** In the over-driven regime (`--warm-cubes 1.1`) it flipped
  to `TERMINAL` in 30 of 30 runs, and the run simply carried on, because the flags are never read.
* **The 3-6-9 schedule is exact but data-independent.** Over every run the interval between convergence events was
  9 steps, 20 events in 180 steps. That is the strength (predictable) and the limit (it cannot react).
* **The stability-feedback rule is the real governor.** `adapt_rate` (bounded 0.001-0.025, with the stability
  signal fed back) does the actual regulation. With default cubes its growth branch is unreachable
  (adjusted stability <= 0.74 < 0.90), so the engine can only hold or shrink its rate.

### What gating buys (extension, `--mode gated`)
Rate changes are applied only on the step that ends a 9-tick window; the other 8 steps hold the rate.

| regime (30 seeds, 180 steps) | rate changes / run, baseline -> gated | breach fraction of steps | Itandis latched (runs) |
|---|---|---|---|
| as written | 2.0 -> 3.0 | 0.000 -> 0.000 | 0 -> 0 |
| warm 1.0 | 178.4 -> 20.0 | 0.0002 -> 0.000 | 1 -> 0 |
| warm 1.1 (over-driven) | 178.5 -> 20.0 | 0.494 -> 0.577 | 30 -> 30 |

Reading it honestly:
1. **Gating does what an interlock should: it bounds and localises change.** About 9x fewer self-modifications,
   each one tied to a logged checkpoint. That is a property you can audit.
2. **It is not a stabiliser.** In the over-driven regime the gated controller breached *more* often (0.577 vs
   0.494) because it responds up to 8 steps late. In the mild regime the difference (1 latched run vs 0) is one run in
   30 and I would not call it evidence.
3. **A clock constrains tempo, not content or direction.** It cannot tell a good update from a bad one.
   The value of the design is that the *place* to put a content check (at each convergence) is fixed and visible.

### Limits an architecture like this must still solve
* **Who owns the clock?** In the source, `SovereignFractalAGI` owns `self.tesla_clock` and could change it. An
  interlock only counts if the governed process cannot edit or bypass it (separate process, read-only code, or
  hash-verified code, as the soul-rule hash in `indefinite.py` does for its rule text).
* **The log is only as honest as its author.** The mirror/ledger audit in `experiment.py` reports 0 mismatches across
  all runs, but it only checks that the log agrees with the log.
* **Everything here is a toy.** "Bio-tone stability" is `0.94 - 28*rate + noise`, not a biosignal.
  Nothing here says anything about real recursive self-improvement in capable systems.

## 2. Ultradian analogy notes

**The analogy.** A fixed short cycle in which a system alternates between consolidating (the "past" tick at 3),
planning (the "future" tick at 6) and synchronising (convergence at 9) resembles the idea that the brain runs on a
roughly 1.5-hour rest/activity rhythm. Treat that as a design *metaphor*, not as support for the number 9.

### Sleep: solid
* The NREM-REM sleep cycle is a well-measured ultradian rhythm. In a retrospective analysis of 369 healthy
  participants from Basel laboratory studies (1994-2000 recordings, 8-hour sleep opportunity), **the median
  cycle was 96 minutes over 6,064 polysomnographically recorded cycles**, with large between-person variability;
  the first cycle is consistently shorter; cycles are modulated by age, sex and sleep pressure.
  Source: *Ultradian sleep cycles: Frequency, duration, and associations with individual and environmental
  factors*, Sleep Health, published online 31 Oct 2023, DOI 10.1016/j.sleh.2023.09.002
  (https://www.sleephealthjournal.org/article/S2352-7218(23)00204-8/fulltext). Cycle definitions follow
  Feinberg and Floyd; see also Feinberg & Floyd, *Systematic trends across the night in human sleep cycles*,
  Psychophysiology 1979 (https://onlinelibrary.wiley.com/doi/10.1111/j.1469-8986.1979.tb02991.x).
* "96 minutes" is a **median of a wide distribution**, not a constant. The paper itself reports large between-person
  variability, so no individual cycle should be assumed to last 96 minutes.

### Daytime: mixed
* **Hypothesis.** Kleitman proposed in 1961-63 that the sleep cycle is the night-time part of a 24-hour *basic
  rest-activity cycle* (BRAC), visible by day as oscillations in alertness. His 1982 review argued in its favour:
  Kleitman, *Basic Rest-Activity Cycle-22 Years Later*, Sleep 5(4):311-317, DOI 10.1093/sleep/5.4.311
  (https://academic.oup.com/sleep/article-abstract/5/4/311/2753285).
* **Supportive.** Lavie, *Ultradian rhythms in alertness - a pupillometric study*, Biological Psychology
  9(1):49-62, 1979: 8 young adults measured every 15 min for 10 h showed 75-125 min rhythms in pupillary
  motility (https://pubmed.ncbi.nlm.nih.gov/534670/). Lavie's 1992 chapter (Springer, DOI
  10.1007/978-1-4471-1969-2_13) lists many studies reporting ~1.5 h cycles in EEG bands, sleep propensity and
  autonomic measures.
* **Cautionary.** Lavie, *Ultradian rhythms in arousal - the problem of masking*, Chronobiology International
  6:21-28, 1989: daytime cycles are of low amplitude and easily masked by arousal level, slower ultradian
  components (especially in the second half of the day) and test conditions
  (https://pubmed.ncbi.nlm.nih.gov/2706701/).
* **Negative.** Neubauer & Freudenthaler, *Ultradian rhythms in cognitive performance: no evidence for a 1.5-h
  rhythm*, Biological Psychology 40(3):281-298, 1995: 60 subjects tested every 10 min for 9 h; with conservative
  spectral analysis there was no significant 90-min periodicity in any variable, and the authors suggest some positive
  reports reflect lenient statistics (https://pubmed.ncbi.nlm.nih.gov/7669837/).

So: a ~1.5 h sleep rhythm is established; a waking BRAC is plausible, partly supported, and contested.

### What the analogy does not support
* **No link to 3-6-9.** The clock counts *steps*. If a step were a minute, 9 would be 9 minutes, not ~96. I found no
  source tying the numbers 3, 6, 9 to ultradian physiology; the tie to Tesla is a symbolic choice in Brandon's design.
* **Fixed vs adaptive.** The biological rhythm varies by person, by cycle number across the night and with sleep
  pressure (Sleep Health 2023). `TeslaRhythmicClock` has a constant period of exactly 9.
  A closer analogue would let the window length respond to the system's own state; that would be a new experiment.
* **Metaphor value only.** The analogy is useful for explaining why a system might alternate "work" and
  "consolidate/review" phases. It adds no evidence that the governor works.

## 3. What would make this a real result
1. Make a convergence event *do* something in the source (gate updates, or run a content check), rather than only count.
2. Move the interlock outside the governed process and hash-verify it.
3. Test whether a state-dependent window beats the fixed 9, and measure against the plain stability rule.
4. Report all of it with the seeds and configs in `results/`, as this package does.
