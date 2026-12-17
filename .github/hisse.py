# Hisse fiyatları: .github/semboller.txt'teki her satır "SEMBOL PARA" (ör. THYAO TRY, AAPL USD, ASML EUR).
# Yahoo Finance'in herkese açık grafik servisinden son fiyatı alıp hisse.json yazar; uygulama bu dosyayı okur.
# Borsa İstanbul için .IS eklenir; euro hisselerinde borsa kodu yazılmadıysa sırayla Avrupa borsaları denenir.
import json, urllib.request, urllib.parse, datetime, time
H = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36", "Accept": "application/json"}
EU = [".DE", ".AS", ".PA", ".MI", ".MC", ".BR", ".HE", ".LS", ".VI", ".SW"]
def q(y):
    for host in ("query1", "query2"):
        try:
            u = f"https://{host}.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(y)}?range=1d&interval=1d"
            m = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=20).read().decode())["chart"]["result"][0]["meta"]
            p = m.get("regularMarketPrice")
            if p and p > 0:
                return {"p": round(float(p), 6), "cur": (m.get("currency") or "").upper(), "t": m.get("regularMarketTime"), "y": y}
        except Exception as e:
            last = e
        time.sleep(0.3)
    return None
out, err = {}, {}
for line in open(".github/semboller.txt", encoding="utf-8"):
    line = line.split("#")[0].strip()
    if not line: continue
    parts = line.split()
    sym, cur = parts[0].upper(), (parts[1].upper() if len(parts) > 1 else "TRY")
    if "." in sym: cands = [sym]
    elif cur == "TRY": cands = [sym + ".IS"]
    elif cur == "EUR": cands = [sym + s for s in EU]
    else: cands = [sym]
    got = None
    for y in cands:
        r = q(y)
        if r and (cur != "EUR" or r["cur"] == "EUR"):
            got = r; break
    if got: out[sym] = got
    else: err[sym] = "bulunamadı"
now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
json.dump({"source": "Yahoo Finance (15 dk gecikmeli olabilir)", "updated": now, "q": out, "err": err}, open("hisse.json", "w"), ensure_ascii=False)
print(len(out), "fiyat,", len(err), "hata", err)
