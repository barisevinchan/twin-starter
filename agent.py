"""Claude Code'u kilitli bir agent olarak çalıştırır.

    python agent.py --check                       # hangi araçları görüyor?
    python agent.py "Son 8 haftada ROAS nasıl?"   # tek soru
    python agent.py --exam                        # Faz 4 sınavı: soru üret, cevaplat, puanla

Agent dosya okuyamaz, komut çalıştıramaz ve internete çıkamaz. Yalnızca server.py araçlarını görür.
Davranışını agent_prompt.md, yeteneklerini server.py belirler. Her çağrı logs/ altına kaydedilir.
"""
import json, os, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path

HERE = Path(__file__).resolve().parent


def ask(prompt):
    claude = shutil.which("claude")
    if not claude:
        sys.exit("Claude Code bulunamadı. Kurup bir kez 'claude' yazarak oturum aç.")
    config = {"mcpServers": {"twin": {"command": sys.executable, "args": [str(HERE / "server.py")]}}}
    command = [claude, "-p", "--output-format", "stream-json", "--verbose", "--no-session-persistence",
               "--tools", "",                       # yerleşik araçların hepsi kapalı
               "--strict-mcp-config", "--mcp-config", json.dumps(config),
               "--allowedTools", "mcp__twin", "--setting-sources", "", "--disable-slash-commands",
               "--append-system-prompt", (HERE / "agent_prompt.md").read_text(encoding="utf-8")]
    with tempfile.TemporaryDirectory() as empty:    # proje klasörünün dışında, boş bir yerde
        run = subprocess.run(command, input=prompt, capture_output=True, text=True, encoding="utf-8", cwd=empty,
                             env={**os.environ, "CLAUDE_CODE_DISABLE_ARTIFACT": "1"})
    events = [json.loads(line) for line in run.stdout.splitlines() if line.startswith("{")]
    log = HERE / "logs" / f"agent-{time.strftime('%Y%m%d-%H%M%S')}.jsonl"
    log.parent.mkdir(exist_ok=True)
    log.write_text(run.stdout, encoding="utf-8")
    start = next((e for e in events if e.get("subtype") == "init"), None)
    end = next((e for e in events if e.get("type") == "result"), None)
    if not start:
        sys.exit("Claude Code başlamadı:\n" + (run.stderr or run.stdout)[-1000:])
    calls = [part["name"] for e in events if e.get("type") == "assistant"
             for part in e["message"]["content"] if part.get("type") == "tool_use"]
    return start, end, calls, log


def check(start):
    tools = start.get("tools", [])
    other = [t for t in tools if not t.startswith("mcp__twin__")]
    server = next((s["status"] for s in start.get("mcp_servers", []) if s["name"] == "twin"), "yok")
    print("sunucu:", server, "· araçlar:", ", ".join(tools) or "yok")
    if other:
        sys.exit(f"DUR: agent fazladan araç görüyor: {other}")


def answer(prompt):
    start, end, calls, log = ask(prompt)
    check(start)
    if not end or end.get("is_error"):
        sys.exit("Cevap alınamadı: " + str((end or {}).get("result", "bilinmiyor")))
    print(f"araç çağrısı: {len(calls)} · kayıt: {log.relative_to(HERE)}")
    return end["result"]


if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        check(ask("Yalnızca 'hazır' yaz.")[0])
    elif sys.argv[1:] == ["--exam"]:
        subprocess.run([sys.executable, "exam.py", "new"], cwd=HERE, check=True)
        questions = (HERE / "exam_questions.json").read_text(encoding="utf-8")
        text = answer("Aşağıdaki soruları araçlarınla cevapla. Yalnızca şu biçimde JSON döndür: "
                      '{"1": 123.4, "2": "search", "3": "BILINMIYOR"}. Sayıları yuvarlama.\n' + questions)
        found = re.search(r"\{.*\}", text, re.S)
        if not found:
            sys.exit("Agent JSON döndürmedi:\n" + text[:500])
        (HERE / "exam_answers.json").write_text(found.group(0), encoding="utf-8")
        subprocess.run([sys.executable, "exam.py", "grade", "exam_answers.json"], cwd=HERE, check=True)
    elif len(sys.argv) == 2 and not sys.argv[1].startswith("-"):
        print(answer(sys.argv[1]))
    else:
        sys.exit(__doc__)
