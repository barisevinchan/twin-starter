# twin: başlangıç kiti

    python -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    python twin.py --broken          # bozuk veri üret
    dbt build --profiles-dir .       # 2 test kırılmalı
    python twin.py                   # temiz veri üret
    dbt build --profiles-dir .       # 4/4 geçmeli
    python server.py                 # MCP sunucusu (stdio)
    python approve.py <karar_id>     # insan onayı
    python progress.py               # regret ve tahmin hatası

Windows'ta ortamı `.venv\Scripts\activate` ile aç.
`twin.py` içindeki TRUE değerlerini agent'a gösterme: ölçümün cevap anahtarı odur.

## Sınavlar

    python faults.py                 # Faz 1: gizli arızalar (başlangıçta 4/12)
    python forecast.py               # Faz 3: model.py dosyanı sınar (başlangıçta %0)
    python exam.py new               # Faz 4: agent için 20 yeni soru
    python exam.py grade cevap.json
    python arena.py                  # Final: solution.py dosyanı 300 yeni şirkette sınar

Kurallar: arena.py, forecast.py ve faults.py değiştirilmez. Çözüm, Company nesnesinin
yalnızca history ve experiment() yüzeyini kullanır; iç değişkenlerine bakmak çözüm sayılmaz.
Python bunu teknik olarak engellemez, bu yüzden notlu kullanımda çözüm kodunu da oku.
faults.py arıza listesini içerir: önce kendi testlerini yaz, dosyayı sınavdan sonra oku.

## Agent: Claude Code

    claude                           # ilk seferde: oturum aç, sonra çık
    python agent.py --check          # yalnızca twin araçlarını görmeli
    python agent.py "Son 8 haftada hangi kanal daha iyi?"
    python agent.py --exam           # yeni 20 soru, cevap ve puan

agent_prompt.md agent'ın davranışını, server.py yeteneklerini belirler; Faz 4'te ikisini de sen geliştirirsin.
agent.py içindeki kilit ayarlarını değiştirme. Claude Code'u kod yazarken normal biçimde (claude)
kullanabilirsin; sınavda ise yalnızca agent.py ile çalıştır, yoksa cevap anahtarını okuyabilir.
Her çağrı hesabının kullanım hakkından harcar.
