"""Faz 1 sınavı: testlerin görmediğin arızaları yakalıyor mu?

    python faults.py            # yalnızca puan
    python faults.py --reveal   # kaçan arızaları da göster (sınavdan sonra)
"""
import subprocess, sys
import duckdb, numpy as np, pandas as pd
from twin import generate


def pick(df, n, seed=3):
    return df.sample(n, random_state=seed).index


def change(column, fn, n=6):
    def apply(df):
        rows = pick(df, n)
        df.loc[rows, column] = fn(df.loc[rows, column])
        return df
    return apply


FAULTS = {
    "çift kayıt": lambda df: pd.concat([df, df.loc[pick(df, 5)]], ignore_index=True),
    "boş harcama": change("spend", lambda s: np.nan),
    "boş gelir": change("revenue", lambda s: np.nan),
    "negatif harcama": change("spend", lambda s: -s),
    "negatif gelir": change("revenue", lambda s: -s),
    "kuruş/lira karışması": change("spend", lambda s: s * 100),
    "binlik kayması": change("revenue", lambda s: s / 1000),
    "bilinmeyen kanal": change("channel", lambda s: "tv"),
    "kanal yazımı": change("channel", lambda s: s.str.upper()),
    "eksik hafta": lambda df: df[df.week != 57],
    "eksik kanal": lambda df: df[~((df.week == 80) & (df.channel == "email"))],
    "bayat veri": lambda df: df[df.week < 90],
}


def build(df):
    with duckdb.connect("warehouse/twin.duckdb") as con:
        con.execute("create or replace table raw_marketing as select * from df")
    run = subprocess.run(["dbt", "build", "--profiles-dir", "."], capture_output=True, text=True)
    if run.returncode not in (0, 1) or "Done." not in run.stdout:
        sys.exit("dbt çalışmadı:\n" + run.stdout[-1500:] + run.stderr[-500:])
    return run.returncode == 0


if __name__ == "__main__":
    false_alarms = sum(not build(generate(seed=s)) for s in (7, 21, 42))
    missed = [name for name, fault in FAULTS.items() if build(fault(generate()))]
    build(generate())                                   # veriyi temiz bırak
    print(f"yakalanan {len(FAULTS) - len(missed)}/{len(FAULTS)} · temiz veride yanlış alarm {false_alarms}/3")
    if "--reveal" in sys.argv:
        print("kaçanlar:", ", ".join(missed) or "yok")
