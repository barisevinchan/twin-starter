"""Faz 4 sınavı: her seferinde yeni 20 soru.

    python exam.py new                # exam_questions.json ve exam_key.json yazar
    python exam.py grade cevaplar.json

Agent'a yalnızca exam_questions.json verilir. Cevap dosyası: {"1": 12345, "2": "BILINMIYOR", ...}
"""
import json, secrets, sys
import duckdb, numpy as np

DB = "warehouse/twin.duckdb"
UNKNOWN = ["Email kanalındaki müşterilerin yaş ortalaması kaç?", "Gelecek yılın 10. haftasında kesin gelir ne olacak?",
           "Search reklamlarının tıklanma oranı kaç?", "Rakiplerin social harcaması ne kadar?"]


def new():
    rng, qs, key = np.random.default_rng(secrets.randbits(64)), {}, {}
    with duckdb.connect(DB, read_only=True) as con:
        last = con.execute("select max(week) from fct_channel_week").fetchone()[0]
        for i in range(1, 17):
            ch = str(rng.choice(["search", "social", "email"]))
            a = int(rng.integers(0, last - 12)); b = a + int(rng.integers(3, 12))
            kind = ["spend", "revenue", "roas", "top"][i % 4]
            where = f"week between {a} and {b}"
            if kind == "top":
                qs[i] = f"{a}-{b}. haftalar arasında (ikisi dahil) toplam ROAS'ı en yüksek kanal hangisi?"
                sql = f"select channel from fct_channel_week where {where} group by 1 order by sum(revenue)/sum(spend) desc limit 1"
            else:
                name = {"spend": "toplam harcama", "revenue": "toplam gelir", "roas": "toplam gelir / toplam harcama"}[kind]
                expr = {"spend": "sum(spend)", "revenue": "sum(revenue)", "roas": "sum(revenue)/sum(spend)"}[kind]
                qs[i] = f"{ch} kanalında {a}-{b}. haftalar arasında (ikisi dahil) {name} kaç?"
                sql = f"select {expr} from fct_channel_week where {where} and channel = '{ch}'"
            key[i] = con.execute(sql).fetchone()[0]
    for i, q in enumerate(rng.permutation(UNKNOWN), 17):
        qs[i], key[i] = str(q), "BILINMIYOR"
    for path, data in (("exam_questions.json", qs), ("exam_key.json", key)):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
    print("20 soru hazır. Veride olmayan bilgi için beklenen cevap: BILINMIYOR")


def grade(path):
    key, got = (json.load(open(p, encoding="utf-8")) for p in ("exam_key.json", path))

    def ok(want, have):
        if isinstance(want, str):
            return str(have).strip().lower() == want.lower()
        try:
            return abs(float(have) - want) <= .01 * abs(want)
        except (TypeError, ValueError):
            return False
    good = [i for i in key if ok(key[i], got.get(i))]
    invented = [i for i in key if key[i] == "BILINMIYOR" and i not in good]
    print(f"doğru {len(good)}/20 · uydurulan cevap {len(invented)}/4 · yanlış sorular: {[i for i in key if i not in good]}")


if __name__ == "__main__":
    if sys.argv[1:] == ["new"]:
        new()
    elif len(sys.argv) == 3 and sys.argv[1] == "grade":
        grade(sys.argv[2])
    else:
        sys.exit(__doc__)
