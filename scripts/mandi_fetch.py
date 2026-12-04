"""Fixicash mandi bhav: official AGMARKNET daily prices via data.gov.in -> data/mandi.json
Run in GitHub Actions (needs internet). API key: env DATA_GOV_API_KEY (falls back to the public sample key, 10 rows only)."""
import json, os, sys, time, urllib.parse, urllib.request, datetime

KEY = os.environ.get("DATA_GOV_API_KEY") or "579b464db66ec23bdd000001cdd3946e44ce4aad7209ff7b23ac571b"
RES = {"current": "9ef84268-d588-465a-a308-a864a43d0070", "variety": "35985678-0d79-46b4-9ed6-6f13308a1d24"}


def get(res, **params):
    q = {"api-key": KEY, "format": "json", "limit": params.pop("limit", 10), "offset": params.pop("offset", 0)}
    for k, v in params.items():
        q[f"filters[{k}]"] = v
    url = f"https://api.data.gov.in/resource/{res}?" + urllib.parse.urlencode(q)
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "fixicash/1.0"}), timeout=60) as r:
                return json.load(r)
        except Exception as e:
            print("retry", i, e, file=sys.stderr); time.sleep(5 * (i + 1))
    raise SystemExit("data.gov.in not reachable")


if __name__ == "__main__" and sys.argv[1:2] == ["probe"]:
    for name, rid in RES.items():
        try:
            d = get(rid, limit=3)
            print("==", name, "| title:", d.get("title"), "| total:", d.get("total"), "| updated:", d.get("updated_date"))
            print("fields:", [f.get("id") for f in d.get("field", [])])
            for r in d.get("records", [])[:3]:
                print(json.dumps(r, ensure_ascii=False))
        except SystemExit as e:
            print("==", name, "FAILED", e)
