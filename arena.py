"""Final problemi: hiç görmediğin şirketlerde bütçe dağıt.

    python arena.py                      # her seferinde yeni 300 şirket
    python arena.py --seed 123 --companies 60   # hızlı, tekrarlanabilir deneme
    python arena.py --solution benim.py  # başka bir çözüm dosyası

Çözüm dosyası tek bir fonksiyon tanımlar: decide(company) -> [search, social, email]
"""
import argparse, importlib.util, secrets
import numpy as np

CHANNELS = ["search", "social", "email"]
BUDGET, HISTORY, EXPERIMENT = 60_000, 104, 26
TODAY = BUDGET * np.array([.3, .5, .2])
GRID = np.array([(a, b, BUDGET - a - b) for a in range(0, BUDGET + 1, 1_000)
                 for b in range(0, BUDGET + 1 - a, 1_000)], float)


class Company:
    """Çözümün kullanabileceği yüzey: history ve experiment()."""

    def __init__(self, rng):
        world = dict(top=rng.uniform(20e3, 100e3, 3), scale=rng.uniform(4e3, 25e3, 3),
                     carry=rng.uniform(0, .7, 3), synergy=rng.uniform(0, 40e3),
                     base=rng.uniform(60e3, 110e3), demand=rng.uniform(10e3, 25e3))
        state = dict(week=0, stock=TODAY.copy(), z=0.0, left=EXPERIMENT)

        def effect(stock):
            h = 1 - np.exp(-stock / world["scale"])
            return h @ world["top"] + world["synergy"] * h[..., 0] * h[..., 1]

        def step(spend_of):
            season = np.sin(2 * np.pi * state["week"] / 52)
            state["z"] = .7 * state["z"] + rng.normal(0, .7)          # gözlenmeyen talep
            spend = np.asarray(spend_of(season, state["z"]), float)
            state["stock"] = (1 - world["carry"]) * spend + world["carry"] * state["stock"]
            revenue = (world["base"] * (1 + .3 * season) + world["demand"] * state["z"]
                       + effect(state["stock"]) + rng.normal(0, 4_000))
            state["week"] += 1
            return [state["week"] - 1, *spend, revenue]

        def experiment(plans):
            plans = np.atleast_2d(np.asarray(plans, float))
            if plans.shape[1] != 3 or not np.isfinite(plans).all() or plans.min() < 0:
                raise ValueError("Her hafta için üç kanala negatif olmayan harcama ver")
            if plans.sum(1).max() > 1.5 * BUDGET + 1:
                raise ValueError("Bir haftada en fazla 90.000 harcanabilir")
            if len(plans) > state["left"]:
                raise ValueError(f"Kalan deney hakkı: {state['left']} hafta")
            state["left"] -= len(plans)
            return np.array([step(lambda s, z, p=p: p) for p in plans])

        def regret(plan):
            plan = np.asarray(plan, float)
            if plan.shape != (3,) or not np.isfinite(plan).all() or plan.min() < 0 or plan.sum() > BUDGET + 1:
                raise ValueError("Plan üç kanal içermeli ve 60.000 sınırını aşmamalı")
            best = (effect(GRID) - GRID.sum(1)).max()
            return max(0.0, (best - (effect(plan) - plan.sum())) / abs(best))

        # sütunlar: hafta, search, social, email, toplam gelir
        self.history = np.array([step(lambda s, z: TODAY * max(.2, 1 + .4 * s + .25 * z)
                                      * rng.uniform(.85, 1.15, 3)) for _ in range(HISTORY)])
        self.experiment = experiment
        self._regret = regret


def evaluate(decide, seed, companies=300):
    scores = {"çözümün": [], "bugünkü plan": [], "eşit dağıtım": []}
    for child in np.random.SeedSequence(seed).spawn(companies):
        company = Company(np.random.default_rng(child))
        judge = company._regret
        del company._regret
        scores["çözümün"].append(judge(decide(company)))
        scores["bugünkü plan"].append(judge(TODAY))
        scores["eşit dağıtım"].append(judge(np.full(3, BUDGET / 3)))
    return {k: np.array(v) for k, v in scores.items()}


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("--solution", default="solution.py")
    args.add_argument("--seed", type=int)
    args.add_argument("--companies", type=int, default=300)
    args = args.parse_args()
    seed = args.seed if args.seed is not None else secrets.randbelow(2**32)
    spec = importlib.util.spec_from_file_location("solution", args.solution)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    print(f"seed={seed} şirket={args.companies}")
    for name, r in evaluate(module.decide, seed, args.companies).items():
        print(f"{name:13} medyan={np.median(r):.1%}  p90={np.quantile(r, .9):.1%}  en kötü={r.max():.1%}")
