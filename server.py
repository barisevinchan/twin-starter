"""Agent'ın görebildiği tek yüzey: okuma serbest, bütçe yalnızca öneri."""
import json, uuid
from pathlib import Path
import duckdb
from mcp.server import MCPServer

DB, BUDGET = str(Path(__file__).parent / "warehouse" / "twin.duckdb"), 60_000
mcp = MCPServer("twin")

@mcp.tool()
def get_channel_kpis(last_weeks: int = 8) -> list[dict]:
    """Kanal bazında harcama, gelir ve ROAS döndürür."""
    with duckdb.connect(DB) as con:
        return con.execute("""
            select channel, round(sum(spend)) as spend, round(sum(revenue)) as revenue,
                   round(sum(revenue) / sum(spend), 2) as roas
            from fct_channel_week
            where week > (select max(week) from fct_channel_week) - ?
            group by channel order by channel""", [last_weeks]).df().to_dict("records")

@mcp.tool()
def propose_budget(plan: dict[str, float], reason: str, expected_profit: float) -> str:
    """Bütçe önerisi kaydeder. Uygulamaz; insan onayı bekler."""
    if set(plan) != {"search", "social", "email"} or min(plan.values()) < 0:
        return "RED: plan üç kanalı da içermeli, negatif değer olamaz"
    if sum(plan.values()) > BUDGET:
        return f"RED: toplam bütçe {BUDGET} sınırını aşıyor"
    decision_id = uuid.uuid4().hex[:8]
    with duckdb.connect(DB) as con:
        con.execute("""create table if not exists decisions (id text, created_at timestamp,
            plan json, reason text, expected_profit double, status text, actual_profit double)""")
        con.execute("insert into decisions values (?, now()::timestamp, ?, ?, ?, 'pending', null)",
                    [decision_id, json.dumps(plan), reason, expected_profit])
    return f"{decision_id} onay bekliyor"

if __name__ == "__main__":
    mcp.run()
