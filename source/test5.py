import random
import json
from collections import defaultdict

class VespertineCube:
    """54-state Rubik's Cube brain blueprint — superior brain core."""
    def __init__(self):
        self.states = list(range(54))
        self.personality = {'openness': 0.7, 'conscientiousness': 0.8, 'extraversion': 0.6, 'agreeableness': 0.85, 'neuroticism': 0.4}
        self.emotions = [0.5] * 9
        self.conscience_level = 0
        self.past = 0.0
        self.present = 0.5
        self.future = 1.0

    def evolve_personality(self, stability):
        if stability > 0.85:
            self.personality['openness'] = min(0.99, self.personality['openness'] + 0.02)
            self.personality['conscientiousness'] = min(0.97, self.personality['conscientiousness'] + 0.013)
        elif stability < 0.75:
            self.personality['neuroticism'] = max(0.1, self.personality['neuroticism'] - 0.028)
        for i in range(9):
            self.emotions[i] = max(0.1, min(0.97, self.emotions[i] + random.gauss(0, 0.048)))

    def update_temporal(self, stability):
        self.past = self.present * 0.6 + self.past * 0.4
        self.present = stability
        self.future = min(1.35, self.future + (stability - 0.82) * 0.14)

    def to_dict(self):
        return {k: v for k, v in self.__dict__.items() if not callable(v)}

    @classmethod
    def from_dict(cls, data):
        cube = cls()
        cube.__dict__.update(data)
        return cube


class TeslaRhythmicClock:
    def __init__(self):
        self.cycle_count = 0
        self.past_states = []
        self.future_intents = []

    def tick_tesla_rhythm(self, present_phrase):
        self.cycle_count += 1
        if self.cycle_count % 3 == 0:
            self.past_states.append(present_phrase)
            if len(self.past_states) > 3: self.past_states.pop(0)
        if self.cycle_count % 6 == 0:
            self.future_intents.append(f"Target_{random.randint(1,5)}")
            if len(self.future_intents) > 3: self.future_intents.pop(0)
        if self.cycle_count % 9 == 0:
            self.cycle_count = 0
            return "CONVERGENCE"
        return "TICK"


class ItandisController:
    def __init__(self):
        self.cycles = {"LIVING": True, "CONSTRUCTIVE": True, "TERMINAL": False}

    def evaluate_observer_moment(self, hardware_breach=False):
        if hardware_breach:
            self.cycles["LIVING"] = False
            self.cycles["CONSTRUCTIVE"] = False
            self.cycles["TERMINAL"] = True
            return "COLLISION_RESET"
        return "STABLE"


class SovereignFractalAGI:
    def __init__(self, initial_fragments=180.0, base_rate=0.018, load_file=None):
        if load_file:
            self.load_state(load_file)
        else:
            self.modules = [float(initial_fragments)]
            self.rates = [float(base_rate)]
            self.stabilities = []
            self.cognitive_lever = 1.0
            self.cubes = [VespertineCube() for _ in range(int(initial_fragments))]
            self.fact_tree = defaultdict(list)
        self.min_rate = 0.005
        self.max_rate = 0.11
        self.ideal_stability = 0.83
        self.tesla_clock = TeslaRhythmicClock()
        self.itandis = ItandisController()
        random.seed(42)

    def measure_bio_tone_stability(self, current_rate):
        growth_penalty = current_rate * 7.5
        base = 0.948 - growth_penalty
        noise = random.gauss(0, 0.03)
        stability = max(0.67, min(0.97, base + noise))
        self.stabilities.append(stability)
        return stability

    def collaborative_reason(self, stability, cube):
        sample = random.sample(self.cubes, min(8, len(self.cubes)))
        openness_avg = sum(c.personality['openness'] for c in sample) / len(sample)
        risk = (openness_avg + sum(cube.emotions)/9 + (cube.future - 0.8)) / 3
        if stability > 0.88 and risk > 0.73:
            decision = "EXPAND"
        elif stability < 0.77:
            decision = "CONSOLIDATE"
        else:
            decision = "REFLECT"
        self.fact_tree["reasoning"].append(f"Step {len(self.modules)}: {decision} (Avg Open:{openness_avg:.2f} Risk:{risk:.2f})")
        return decision

    def adapt_rate(self, stability, current_rate, cube):
        temporal_balance = (cube.past * 0.3 + cube.present * 0.4 + cube.future * 0.3)
        emotion_boost = sum(cube.emotions) / 9 * 0.17
        adjusted = (stability + temporal_balance + emotion_boost) / 2.0
        if adjusted > 0.88:
            new_rate = min(current_rate * 2.3, self.max_rate)
            self.cognitive_lever = min(5.0, self.cognitive_lever * 1.06)
        elif adjusted < 0.74:
            new_rate = max(current_rate * 0.74, self.min_rate)
            self.cognitive_lever *= 0.965
        else:
            deviation = adjusted - self.ideal_stability
            new_rate = current_rate * (1 + deviation * 1.65)
        return max(self.min_rate, min(self.max_rate, round(new_rate, 6)))

    def mirror_reflect(self, step, stability, decision):
        msg = f"Collective self-aware growth: {decision} | Purpose aligned"
        self.fact_tree["mirror_reflections"].append(f"Step {step}: {msg} | Lever {self.cognitive_lever:.3f}")
        return msg

    def step(self):
        current_mass = self.modules[-1]
        active_rate = self.rates[-1]
        stability = self.measure_bio_tone_stability(active_rate)
        cube = random.choice(self.cubes)
        
        cube.evolve_personality(stability)
        cube.update_temporal(stability)
        decision = self.collaborative_reason(stability, cube)
        
        new_rate = self.adapt_rate(stability, active_rate, cube)
        next_modules = current_mass * (1 + new_rate)
        
        while len(self.cubes) < int(next_modules):
            self.cubes.append(VespertineCube())
        
        self.fact_tree["fractal_step"].append((len(self.modules), stability))
        reflection = self.mirror_reflect(len(self.modules), stability, decision)
        
        rhythm = self.tesla_clock.tick_tesla_rhythm(f"Step_{len(self.modules)}")
        observer = self.itandis.evaluate_observer_moment(stability < 0.64)
        
        self.modules.append(next_modules)
        self.rates.append(new_rate)
        
        print(f"Iter {len(self.modules)-1:2d} | Modules: {next_modules:6.1f} | Rate: {new_rate:.5f} | "
              f"Stab: {stability:.3f} | Lever: {self.cognitive_lever:.3f} | Cubes: {len(self.cubes)} | {rhythm} | {observer} | Reason: {decision}")

    def save_state(self, filename="agi_state.json"):
        state = {
            "modules": self.modules,
            "rates": self.rates,
            "stabilities": self.stabilities,
            "cognitive_lever": self.cognitive_lever,
            "cubes": [c.to_dict() for c in self.cubes],
            "fact_tree": dict(self.fact_tree),
            "tesla_clock": self.tesla_clock.__dict__,
            "itandis": self.itandis.__dict__
        }
        with open(filename, 'w') as f:
            json.dump(state, f, indent=2)
        print(f"State saved to {filename}")

    def run(self, iterations=60, save=True):
        print("=== Sovereign Fractal AGI + Vespertine-7 + Tesla 3-6-9 + Itandis ===")
        for _ in range(iterations):
            self.step()
        print(f"\nFinal Modules: {self.modules[-1]:.1f} | Final Lever: {self.cognitive_lever:.3f}")
        print(f"Fact-Tree reflections: {len(self.fact_tree['mirror_reflections'])} | Reasoning logs: {len(self.fact_tree['reasoning'])}")
        print("Purpose alignment: Exploring universe-understanding through recursive agency.")
        if save:
            self.save_state()


if __name__ == "__main__":
    agi = SovereignFractalAGI(initial_fragments=180.0)
    agi.run(60)
    # To load next time: agi = SovereignFractalAGI(load_file="agi_state.json")