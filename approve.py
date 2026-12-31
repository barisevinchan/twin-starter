"""Yalnızca insan çalıştırır: python approve.py <karar_id>"""
import json, sys
import duckdb
from twin import profit

with duckdb.connect("warehouse/twin.duckdb") as con:
    row = con.execute("select plan, expected_profit from decisions where id = ? and status = 'pending'",
                      [sys.argv[1]]).fetchone()
    if not row:
        sys.exit("Bekleyen karar bulunamadı")
    print(row)
    if input("Onaylıyor musun? (evet/hayır) ") != "evet":
        con.execute("update decisions set status = 'rejected' where id = ?", [sys.argv[1]])
        sys.exit("Reddedildi")
    actual = profit(json.loads(row[0]))
    con.execute("update decisions set status = 'applied', actual_profit = ? where id = ?", [actual, sys.argv[1]])
    print(f"beklenen {row[1]:,.0f} · gerçekleşen {actual:,.0f}")
