"""Karar kalitesi özeti: python progress.py"""
import json
import duckdb
from twin import regret

with duckdb.connect("warehouse/twin.duckdb") as con:
    rows = con.execute("""select created_at, plan, expected_profit, actual_profit
        from decisions where status = 'applied' order by created_at""").fetchall()
for when, plan, expected, actual in rows:
    print(f"{when:%Y-%m-%d} regret={regret(json.loads(plan)):.1%} tahmin hatası={abs(expected - actual) / abs(actual):.1%}")
