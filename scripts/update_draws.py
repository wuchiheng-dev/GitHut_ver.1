#!/usr/bin/env python3
"""Fetch Bingo Bingo draws and update data/draws.json.
The upstream site's structure and access policy can change; failures are logged.
"""
import json, re, sys
from datetime import datetime, timezone
from pathlib import Path
import requests

OUT = Path("data/draws.json")
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; BingoBingoPages/1.0)"}
URLS = [
    "https://apislb.taiwanlottery.com/TLCAPIWeB/Lottery/LatestBingoResult",
    "https://api.taiwanlottery.com/TLCAPIWeB/Lottery/LatestBingoResult",
    "https://lotto.auzonet.com/bingobingoV1.php",
]

def clean_issue(v):
    s = re.sub(r"\D", "", str(v or ""))
    return s if len(s) >= 6 else ""

def valid_draw(issue, date, nums):
    try: nums = sorted(set(int(x) for x in nums))
    except Exception: return None
    issue = clean_issue(issue)
    if not issue or len(nums) != 20 or any(n < 1 or n > 80 for n in nums):
        return None
    return {"issue": issue, "date": str(date or "")[:20], "numbers": nums}

def walk_json(obj, found):
    if isinstance(obj, dict):
        keys = {str(k).lower(): k for k in obj}
        issue = next((obj[keys[k]] for k in keys if any(t in k for t in ("drawterm","period","issue","期別","期號"))), None)
        date = next((obj[keys[k]] for k in keys if any(t in k for t in ("drawdate","date","開獎日期","日期"))), "")
        for k,v in obj.items():
            if isinstance(v, list):
                ints = []
                for x in v:
                    if isinstance(x, (int,float)) or (isinstance(x,str) and x.strip().isdigit()):
                        ints.append(int(x))
                if len(ints) == 20:
                    d = valid_draw(issue, date, ints)
                    if d: found.append(d)
            walk_json(v, found)
    elif isinstance(obj, list):
        for x in obj: walk_json(x, found)

def parse_response(resp):
    found = []
    try:
        walk_json(resp.json(), found)
    except Exception:
        pass
    # HTML fallback: detect issue/date plus a nearby block of exactly 20 marked balls.
    if not found:
        html = resp.text
        issue_matches = list(re.finditer(r"(?:第\s*)?(\d{8,12})\s*期", html))
        for m in issue_matches:
            window = html[m.start():m.start()+12000]
            date_m = re.search(r"(20\d{2}[-/]\d{1,2}[-/]\d{1,2})", window)
            # Accept only explicit number-list containers, not arbitrary page digits.
            candidates = re.findall(r"(?:開出號碼|開獎號碼|numbers|balls)[^<]{0,80}((?:\D*\d{1,2}){20})", window, re.I)
            for c in candidates:
                ns = [int(x) for x in re.findall(r"\d{1,2}", c)]
                d = valid_draw(m.group(1), date_m.group(1) if date_m else "", ns)
                if d: found.append(d); break
    return found

def main():
    collected = []
    errors = []
    for url in URLS:
        try:
            r = requests.get(url, headers=HEADERS, timeout=25)
            r.raise_for_status()
            got = parse_response(r)
            if got:
                print(f"{url}: parsed {len(got)} draws")
                collected.extend(got)
                if len(collected) >= 10: break
            else:
                errors.append(f"{url}: response received but no valid 20-number draw records found")
        except Exception as e:
            errors.append(f"{url}: {type(e).__name__}: {e}")
    # Merge valid new data with existing cache; retain 500 latest.
    old = []
    if OUT.exists():
        try: old = json.loads(OUT.read_text(encoding="utf-8")).get("draws", [])
        except Exception: pass
    merged = {}
    for d in old + collected:
        v = valid_draw(d.get("issue"), d.get("date"), d.get("numbers", []))
        if v: merged[v["issue"]] = v
    draws = sorted(merged.values(), key=lambda x: int(x["issue"]), reverse=True)[:500]
    if not collected:
        print("No new draws found. " + " | ".join(errors), file=sys.stderr)
        if not draws: sys.exit(1)
        print("Keeping existing cached data; workflow will not overwrite with empty data.")
        return
    OUT.parent.mkdir(exist_ok=True)
    payload = {
        "updated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": "GitHub Actions auto-fetch; verify against official Taiwan Lottery results",
        "draws": draws
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Updated {OUT}: {len(draws)} draws")

if __name__ == "__main__":
    main()
