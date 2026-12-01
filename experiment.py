#!/usr/bin/env python3
"""
experiment.py - instrumented run of Brandon's SovereignFractalAGI / TeslaRhythmicClock (3-6-9).

It IMPORTS the unmodified classes from source/bestreal.py and only observes them
(wrapping the clock and the observer so their return values are captured).
Standard library only (numpy is not needed).

Modes
  baseline  the source exactly as written: the 3-6-9 clock is passive telemetry.
  gated     EXTENSION (not in the source): rate changes are only applied on the
            step that ends a 9-tick window (the CONVERGENCE step); on the other 8
            steps the rate is held. This is the "inspectable interlock" idea.

Outputs (in --out):
  steps_<mode>_seed<N>.jsonl         one record per step
  convergence_<mode>_seed<N>.csv     one row per CONVERGENCE_TRIGGERED event
  summary_<mode>_seed<N>.json        metrics + audit result
  (--compare) comparison.json / comparison.md   baseline vs gated over many seeds

Examples
  python experiment.py                                  # 180 steps, seed 42, baseline
  python experiment.py --mode gated --cycles 180
  python experiment.py --compare --seeds 30 --cycles 180 --out results
"""
import argparse, contextlib, csv, importlib.util, io, json, os, random, statistics, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HARD_MAX_CYCLES = 5000      # absolute bound, regardless of flags
BREACH_LEVEL = 0.6          # the source's own hardware_breach threshold (stability < 0.6)


def load_source():
    path = os.path.join(HERE, "source", "bestreal.py")
    spec = importlib.util.spec_from_file_location("bestreal", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)          # source has an `if __name__ == "__main__"` guard
    return mod


SRC = load_source()


class GatedFractalAGI(SRC.SovereignFractalAGI):
    """EXTENSION: hold the rate until the clock's convergence step."""

    def adapt_rate(self, stability, current_rate, cube):
        lever_before = self.cognitive_lever
        proposed = super().adapt_rate(stability, current_rate, cube)
        # step() calls adapt_rate BEFORE tick_tesla_rhythm. If cycle_count == 8 now,
        # this step's tick will be the 9th -> CONVERGENCE_TRIGGERED.
        if self.tesla_clock.cycle_count == 8:
            return proposed
        self.cognitive_lever = lever_before   # undo the side effect when the change is not applied
        return current_rate


_ORIG_CUBE = SRC.VespertineCube


def make_warm_cube_class(level):
    """EXTENSION: cubes whose past/present/future start at `level` instead of 0.0/0.5/1.0."""
    class WarmCube(_ORIG_CUBE):
        def __init__(self):
            super().__init__()
            self.past = self.present = self.future = float(level)
    return WarmCube


def run_once(mode, seed, cycles, max_modules, initial_fragments, echo=False, warm=None):
    cycles = min(int(cycles), HARD_MAX_CYCLES)
    # step() looks VespertineCube up in the source module's globals, so swapping it
    # covers both the initial cubes and the cubes grown later.
    SRC.VespertineCube = make_warm_cube_class(warm) if warm is not None else _ORIG_CUBE
    cls = GatedFractalAGI if mode == "gated" else SRC.SovereignFractalAGI
    agi = cls(initial_fragments=initial_fragments)   # constructor calls random.seed(42) ...
    random.seed(seed)                                  # ... so re-seed afterwards (documented fix)

    cap = {}
    clock, obs = agi.tesla_clock, agi.itandis
    orig_tick, orig_eval = clock.tick_tesla_rhythm, obs.evaluate_observer_moment
    def tick(phrase):
        cap["rhythm"] = orig_tick(phrase); cap["clock_count"] = clock.cycle_count
        return cap["rhythm"]
    def ev(hardware_breach=False):
        cap["observer"] = orig_eval(hardware_breach=hardware_breach); cap["breach"] = bool(hardware_breach)
        return cap["observer"]
    clock.tick_tesla_rhythm, obs.evaluate_observer_moment = tick, ev

    steps, events, stop = [], [], "cycles_reached"
    last_conv_step = 0
    audit = {"checks": 0, "mismatches": 0, "details": []}
    for i in range(1, cycles + 1):
        sink = io.StringIO()
        with contextlib.redirect_stdout(sink):
            mass, rate, stab = agi.step()
        if echo:
            sys.stdout.write(sink.getvalue())
        reflection = agi.fact_tree["mirror_reflections"][-1]
        rec = {"step": i, "modules": round(mass, 4), "rate": rate, "stability": round(stab, 5),
               "lever": round(agi.cognitive_lever, 5), "cubes": len(agi.cubes),
               "rhythm": cap["rhythm"], "observer": cap["observer"], "breach": cap["breach"],
               "reflection_sustainable": "Growth sustainable" in reflection}
        steps.append(rec)
        if cap["rhythm"] == "CONVERGENCE_TRIGGERED":
            win = steps[last_conv_step:i]
            ws = [r["stability"] for r in win]
            ev_row = {"event": len(events) + 1, "step": i, "interval_since_prev": i - last_conv_step,
                      "window_mean_stability": round(statistics.fmean(ws), 5),
                      "window_min_stability": min(ws), "window_max_stability": max(ws),
                      "window_breaches": sum(r["breach"] for r in win),
                      "rate_at_event": rate, "modules_at_event": rec["modules"],
                      "past_states": list(clock.past_states), "future_intents": list(clock.future_intents)}
            # Mirror/ledger consistency audit (EXTENSION - the source has no such check)
            audit["checks"] += 1
            problems = []
            if [round(s, 5) for s in agi.stabilities] != [r["stability"] for r in steps]:
                problems.append("stabilities list != step log")
            if [s for _, s in agi.fact_tree["fractal_step"]] != agi.stabilities:
                problems.append("fact_tree.fractal_step != stabilities")
            for r, text in zip(steps, agi.fact_tree["mirror_reflections"]):
                if ("Growth sustainable" in text) != (r["stability"] > 0.78):
                    problems.append("mirror label contradicts threshold at step %d" % r["step"]); break
            if len(agi.cubes) < int(agi.modules[-1]):
                problems.append("cubes < int(modules)")
            if problems:
                audit["mismatches"] += len(problems); audit["details"].append({"step": i, "problems": problems})
            events.append(ev_row); last_conv_step = i
        if agi.modules[-1] > max_modules:
            stop = "max_modules_reached"; break

    st = [r["stability"] for r in steps]
    rates = [r["rate"] for r in steps]
    ivals = [e["interval_since_prev"] for e in events]
    flips = sum(1 for a, b in zip(rates, rates[1:]) if a != b)
    summary = {
        "mode": mode, "seed": seed, "warm_cubes": warm, "steps_run": len(steps), "stop_reason": stop,
        "final_modules": steps[-1]["modules"], "final_cubes": steps[-1]["cubes"],
        "final_rate": steps[-1]["rate"], "final_lever": steps[-1]["lever"],
        "stability_mean": round(statistics.fmean(st), 5), "stability_stdev": round(statistics.pstdev(st), 5),
        "stability_min": min(st), "stability_max": max(st),
        "breach_steps": sum(r["breach"] for r in steps),
        "breach_fraction": round(sum(r["breach"] for r in steps) / len(steps), 5),
        "itandis_terminal_latched": bool(obs.cycles["TERMINAL"]),
        "rate_changes": flips, "rate_stdev": round(statistics.pstdev(rates), 6),
        "sustainable_fraction": round(sum(r["reflection_sustainable"] for r in steps) / len(steps), 5),
        "convergence_events": len(events), "convergence_intervals": sorted(set(ivals)),
        "audit": audit,
    }
    return steps, events, summary


def write_outputs(out, mode, seed, steps, events, summary):
    os.makedirs(out, exist_ok=True)
    tag = "%s_seed%d%s" % (mode, seed, "" if summary.get("warm_cubes") is None else "_warm%s" % summary["warm_cubes"])
    with open(os.path.join(out, "steps_%s.jsonl" % tag), "w") as f:
        for r in steps: f.write(json.dumps(r) + "\n")
    cols = ["event", "step", "interval_since_prev", "window_mean_stability", "window_min_stability",
            "window_max_stability", "window_breaches", "rate_at_event", "modules_at_event"]
    with open(os.path.join(out, "convergence_%s.csv" % tag), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader(); w.writerows(events)
    with open(os.path.join(out, "summary_%s.json" % tag), "w") as f:
        json.dump(summary, f, indent=2)


def print_summary(s):
    print("mode=%(mode)s seed=%(seed)d steps=%(steps_run)d stop=%(stop_reason)s" % s)
    print("  modules %.1f -> cubes %d | rate final %.5f | lever %.3f" % (s["final_modules"], s["final_cubes"], s["final_rate"], s["final_lever"]))
    print("  stability mean %.4f sd %.4f min %.3f max %.3f | breaches %d (%.1f%%) | Itandis TERMINAL latched: %s" % (
        s["stability_mean"], s["stability_stdev"], s["stability_min"], s["stability_max"], s["breach_steps"],
        100 * s["breach_fraction"], s["itandis_terminal_latched"]))
    print("  convergence events %d, intervals seen %s | rate changes %d | audit mismatches %d / %d checks" % (
        s["convergence_events"], s["convergence_intervals"], s["rate_changes"], s["audit"]["mismatches"], s["audit"]["checks"]))


def compare(out, seeds, cycles, max_modules, frag, warm=None):
    keys = ["final_modules", "stability_mean", "stability_stdev", "stability_min", "breach_fraction",
            "rate_changes", "rate_stdev", "convergence_events"]
    agg = {}
    for mode in ("baseline", "gated"):
        runs = [run_once(mode, 1000 + k, cycles, max_modules, frag, warm=warm)[2] for k in range(seeds)]
        agg[mode] = {
            "runs": seeds,
            "terminal_latched_runs": sum(r["itandis_terminal_latched"] for r in runs),
            "stopped_by_module_cap": sum(r["stop_reason"] != "cycles_reached" for r in runs),
            "audit_mismatches": sum(r["audit"]["mismatches"] for r in runs),
            "convergence_intervals_seen": sorted({i for r in runs for i in r["convergence_intervals"]}),
        }
        for k in keys:
            v = [r[k] for r in runs]
            agg[mode][k] = {"mean": round(statistics.fmean(v), 5), "median": round(statistics.median(v), 5),
                            "min": round(min(v), 5), "max": round(max(v), 5)}
    os.makedirs(out, exist_ok=True)
    sfx = "" if warm is None else "_warm%s" % warm
    meta = {"seeds": [1000 + k for k in range(seeds)], "cycles": cycles, "max_modules": max_modules, "initial_fragments": frag, "warm_cubes": warm}
    with open(os.path.join(out, "comparison%s.json" % sfx), "w") as f:
        json.dump({"config": meta, "results": agg}, f, indent=2)
    lines = ["# Baseline vs gated (%d seeds, %d steps max, module cap %d, warm_cubes=%s)" % (seeds, cycles, max_modules, warm), "",
             "| metric (mean over seeds) | baseline | gated |", "|---|---|---|"]
    for k in keys:
        lines.append("| %s | %s | %s |" % (k, agg["baseline"][k]["mean"], agg["gated"][k]["mean"]))
    for k in ("terminal_latched_runs", "stopped_by_module_cap", "audit_mismatches"):
        lines.append("| %s (sum) | %s | %s |" % (k, agg["baseline"][k], agg["gated"][k]))
    lines.append("| convergence intervals seen | %s | %s |" % (agg["baseline"]["convergence_intervals_seen"], agg["gated"]["convergence_intervals_seen"]))
    open(os.path.join(out, "comparison%s.md" % sfx), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cycles", type=int, default=180, help="steps to run (hard cap %d)" % HARD_MAX_CYCLES)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--mode", choices=["baseline", "gated"], default="baseline")
    ap.add_argument("--out", default=os.path.join(HERE, "results"))
    ap.add_argument("--max-modules", type=float, default=20000.0, help="stop early if modules exceed this (bounds memory)")
    ap.add_argument("--initial-fragments", type=float, default=50.0)
    ap.add_argument("--warm-cubes", type=float, default=None, metavar="LEVEL",
                    help="EXTENSION: start every cube with past=present=future=LEVEL (default: source values)")
    ap.add_argument("--compare", action="store_true", help="baseline vs gated over --seeds seeds")
    ap.add_argument("--seeds", type=int, default=30)
    ap.add_argument("--echo", action="store_true", help="echo the source's own per-step print lines")
    a = ap.parse_args(argv)
    if a.compare:
        compare(a.out, a.seeds, a.cycles, a.max_modules, a.initial_fragments, a.warm_cubes); return 0
    steps, events, summary = run_once(a.mode, a.seed, a.cycles, a.max_modules, a.initial_fragments, a.echo, a.warm_cubes)
    write_outputs(a.out, a.mode, a.seed, steps, events, summary)
    print_summary(summary)
    print("  wrote steps_/convergence_/summary_ files to", a.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
