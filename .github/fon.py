# Fon fiyatları: .github/fonlar.txt'teki her satır bir TEFAS fon kodu (ör. HLL).
# TEFAS'ın herkese açık fiyat geçmişi servisinden günlük birim fiyatları alıp fon.json yazar; uygulama bu dosyayı okur.
# Sadece fon kodları; adet, tutar ya da kişi bilgisi yoktur. Günde birkaç kez çalışması yeter: 6 saatten yeni dosya varsa atlar.
import json, urllib.request, urllib.parse, datetime, os, time
H = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36",
     "Accept": "application/json, text/javascript, */*; q=0.01", "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
     "X-Requested-With": "XMLHttpRequest", "Origin": "https://www.tefas.gov.tr", "Referer": "https://www.tefas.gov.tr/TarihselVeriler.aspx"}
URL = "https://www.tefas.gov.tr/api/DB/BindHistoryInfo"
now = datetime.datetime.now(datetime.timezone.utc)
old = {}
if os.path.exists("fon_old.json"):
    try: old = json.load(open("fon_old.json", encoding="utf-8"))
    except Exception: old = {}
codes = []
for line in open(".github/fonlar.txt", encoding="utf-8"):
    line = line.split("#")[0].strip().upper()
    if line: codes.append(line.split()[0])
try:
    upd = datetime.datetime.fromisoformat(old.get("updated", "2000-01-01T00:00:00+00:00"))
except Exception:
    upd = datetime.datetime(2000, 1, 1, tzinfo=datetime.timezone.utc)
F = old.get("f", {})
if (now - upd).total_seconds() < 6 * 3600 and all(c in F for c in codes):
    json.dump(old, open("fon.json", "w"), ensure_ascii=False); print("güncel, atlandı"); raise SystemExit
LOG = []
def get(code, a, b):
    body = urllib.parse.urlencode({"fontip": "YAT", "sfontur": "", "fonkod": code, "fongrup": "", "bastarih": a.strftime("%d.%m.%Y"),
                                   "bittarih": b.strftime("%d.%m.%Y"), "fonturkod": "", "fonunvantip": ""}).encode()
    r = urllib.request.urlopen(urllib.request.Request(URL, data=body, headers=H), timeout=12).read().decode("utf-8", "replace")
    if not r.lstrip().startswith("{"): raise ValueError("JSON değil: " + r[:60].replace("\n", " "))
    return json.loads(r).get("data") or []
T0 = time.time()
for code in codes:
    if time.time() - T0 > 75: LOG.append("süre doldu"); break
    have = F.get(code, {})
    start = (now - datetime.timedelta(days=10)) if len(have) > 30 else (now - datetime.timedelta(days=400))
    a = start
    while a < now:
        b = min(a + datetime.timedelta(days=60), now)
        try:
            for row in get(code, a, b):
                p = float(row.get("FIYAT") or 0)
                d = datetime.datetime.fromtimestamp(int(row["TARIH"]) / 1000, datetime.timezone.utc) + datetime.timedelta(hours=3)
                if p > 0: have[d.strftime("%Y-%m-%d")] = round(p, 6)
        except Exception as e:
            LOG.append(f"{code} {a:%d.%m}-{b:%d.%m}: {str(e)[:80]}"); print(LOG[-1]); break
        a = b + datetime.timedelta(days=1); time.sleep(0.5)
        if time.time() - T0 > 75: break
    if have: F[code] = dict(sorted(have.items())[-420:])
json.dump({"source": "TEFAS", "updated": now.isoformat(timespec="seconds"), "f": F, "log": LOG[-12:]}, open("fon.json", "w"), ensure_ascii=False)
print({k: len(v) for k, v in F.items()}, LOG[-3:])
