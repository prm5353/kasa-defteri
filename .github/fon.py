# Fon fiyatları: .github/fonlar.txt'teki her satır bir TEFAS fon kodu (ör. HLL).
# TEFAS'ın herkese açık fiyat servisinden (tefas.gov.tr/api/funds/fonFiyatBilgiGetir) günlük birim fiyatları alıp fon.json yazar.
# Sadece fon kodları; adet, tutar ya da kişi bilgisi yoktur. 6 saatten yeni dosya varsa atlar.
import json, urllib.request, datetime, os, time
H = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
     "Content-Type": "application/json", "Accept": "application/json, text/plain, */*"}
URL = "https://www.tefas.gov.tr/api/funds/fonFiyatBilgiGetir"
now = datetime.datetime.now(datetime.timezone.utc)
old = {}
if os.path.exists("fon_old.json"):
    try: old = json.load(open("fon_old.json", encoding="utf-8"))
    except Exception: old = {}
codes = []
for line in open(".github/fonlar.txt", encoding="utf-8"):
    line = line.split("#")[0].strip().upper()
    if line: codes.append(line.split()[0])
try: upd = datetime.datetime.fromisoformat(old.get("updated", "2000-01-01T00:00:00+00:00"))
except Exception: upd = datetime.datetime(2000, 1, 1, tzinfo=datetime.timezone.utc)
F = old.get("f", {})
if (now - upd).total_seconds() < 6 * 3600 and all(c in F and F[c] for c in codes):
    json.dump(old, open("fon.json", "w"), ensure_ascii=False); print("güncel, atlandı"); raise SystemExit
LOG = []
def day(raw):
    s = str(raw)
    if s.isdigit(): return (datetime.datetime.fromtimestamp(int(s) / 1000, datetime.timezone.utc) + datetime.timedelta(hours=3)).strftime("%Y-%m-%d")
    for f in ("%Y-%m-%d", "%d.%m.%Y", "%Y-%m-%dT%H:%M:%S"):
        try: return datetime.datetime.strptime(s[:19] if "T" in s else s[:10], f).strftime("%Y-%m-%d")
        except Exception: pass
    return None
T0 = time.time()
for code in codes:
    if time.time() - T0 > 75: LOG.append("süre doldu"); break
    have = F.get(code, {})
    per = 1 if len(have) > 30 else 12
    try:
        body = json.dumps({"fonKodu": code, "dil": "TR", "periyod": per}).encode()
        r = urllib.request.urlopen(urllib.request.Request(URL, data=body, headers=H), timeout=20).read().decode("utf-8", "replace")
        rows = json.loads(r).get("resultList") or []
        for row in rows:
            d, p = day(row.get("tarih")), float(row.get("fiyat") or 0)
            if d and p > 0: have[d] = round(p, 6)
        if not rows: LOG.append(f"{code}: boş yanıt {r[:80]}")
    except Exception as e:
        LOG.append(f"{code}: {str(e)[:100]}")
    if LOG: print(LOG[-1])
    if have: F[code] = dict(sorted(have.items())[-420:])
    time.sleep(0.5)
json.dump({"source": "TEFAS", "updated": now.isoformat(timespec="seconds"), "f": F, "log": LOG[-12:]}, open("fon.json", "w"), ensure_ascii=False)
print({k: len(v) for k, v in F.items()}, LOG[-3:])
