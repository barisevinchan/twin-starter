"""Sahte şirket: gerçek kanal etkisini yalnızca bu dosya bilir."""
import itertools, sys
import duckdb, numpy as np, pandas as pd

TRUE = {"search": (90_000, 20_000), "social": (60_000, 15_000), "email": (25_000, 4_000)}
BUDGET = 60_000

def lift(channel, spend):
    top, scale = TRUE[channel]
    return top * (1 - np.exp(-spend / scale))      # azalan getiri

def profit(plan):
    return sum(lift(c, s) - s for c, s in plan.items())

def best_plan(step=1_000):
    grid = range(0, BUDGET + step, step)
    plans = ({"search": a, "social": b, "email": BUDGET - a - b}
             for a, b in itertools.product(grid, grid) if a + b <= BUDGET)
    return max(plans, key=profit)

def regret(plan):
    best = profit(best_plan())
    return (best - profit(plan)) / best            # 0 = en iyi karar

def generate(weeks=104, seed=7, broken=False):
    rng, rows = np.random.default_rng(seed), []
    for w in range(weeks):
        season = 1 + 0.4 * np.sin(2 * np.pi * w / 52)
        for c, share in {"search": .3, "social": .5, "email": .2}.items():
            spend = BUDGET * share * season * rng.uniform(.8, 1.2)
            organic = 30_000 * season              # sezon hem harcamayı hem geliri iter
            rows.append((w, c, spend, organic + lift(c, spend) + rng.normal(0, 3_000)))
    df = pd.DataFrame(rows, columns=["week", "channel", "spend", "revenue"])
    if broken:                                     # tatbikat: çift kayıt + boş harcama
        df = pd.concat([df, df.sample(10, random_state=seed)], ignore_index=True)
        df.loc[df.sample(5, random_state=1).index, "spend"] = None
    return df

if __name__ == "__main__":
    df = generate(broken="--broken" in sys.argv)
    with duckdb.connect("warehouse/twin.duckdb") as con:
        con.execute("create or replace table raw_marketing as select * from df")
    roas = df.groupby("channel").revenue.sum() / df.groupby("channel").spend.sum()
    naive = (BUDGET * roas / roas.sum()).to_dict()
    today = {"search": 18_000, "social": 30_000, "email": 12_000}
    print("satır:", len(df))
    for name, plan in {"bugünkü": today, "ROAS'a göre": naive, "en iyi": best_plan()}.items():
        print(f"{name:12} regret={regret(plan):.1%}", {c: round(s) for c, s in plan.items()})
