"""tickers.json에 있는 종목의 종가를 받아 prices.json으로 저장한다.

국내(6자리 코드)는 네이버 증권, 실패하면 야후 파이낸스(.KS/.KQ)를 쓰고,
해외 종목과 달러 환율은 야후 파이낸스를 쓴다. 외부 패키지 없이 동작한다.
"""
import json
import sys
import time
import urllib.request
from datetime import datetime, timezone, timedelta

UA = {"User-Agent": "Mozilla/5.0 (price-fetcher)"}
KST = timezone(timedelta(hours=9))


def get_json(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode("utf-8"))


def num(s):
    return float(str(s).replace(",", ""))


def naver(code):
    d = get_json(f"https://m.stock.naver.com/api/stock/{code}/basic")
    return {"name": d.get("stockName") or code, "price": num(d["closePrice"]), "cur": "KRW",
            "date": d.get("localTradedAt", "")[:10]}


def yahoo(sym):
    d = get_json(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=5d&interval=1d")
    meta = d["chart"]["result"][0]["meta"]
    ts = meta.get("regularMarketTime")
    return {"name": meta.get("longName") or meta.get("shortName") or sym, "price": float(meta["regularMarketPrice"]),
            "cur": meta.get("currency", "USD"),
            "date": datetime.fromtimestamp(ts, KST).strftime("%Y-%m-%d") if ts else ""}


def main():
    cfg = json.load(open("tickers.json", encoding="utf-8"))
    try:
        old = json.load(open("prices.json", encoding="utf-8"))
    except Exception:
        old = {"items": {}, "fx": {}}
    items, failed = dict(old.get("items", {})), []

    for code in cfg.get("krx", []):
        got = None
        for fn in (lambda: naver(code), lambda: yahoo(code + ".KS"), lambda: yahoo(code + ".KQ")):
            try:
                got = fn()
                break
            except Exception as e:
                print(f"{code}: {e}", file=sys.stderr)
        if got:
            got["cur"] = "KRW"
            items[code] = got
        else:
            failed.append(code)
        time.sleep(0.3)

    for sym in cfg.get("us", []):
        try:
            items[sym.upper()] = yahoo(sym)
        except Exception as e:
            print(f"{sym}: {e}", file=sys.stderr)
            failed.append(sym)
        time.sleep(0.3)

    fx = dict(old.get("fx", {}))
    try:
        fx["USDKRW"] = round(yahoo("KRW=X")["price"], 2)
    except Exception as e:
        print(f"FX: {e}", file=sys.stderr)

    out = {"updated": datetime.now(KST).strftime("%Y-%m-%d %H:%M KST"), "fx": fx, "items": items, "failed": failed}
    json.dump(out, open("prices.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"ok {len(items)} items, failed: {failed}")
    if failed and len(failed) == len(cfg.get("krx", [])) + len(cfg.get("us", [])):
        sys.exit(1)


if __name__ == "__main__":
    main()
