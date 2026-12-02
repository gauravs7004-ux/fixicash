# Fixicash daily rate update

`data/rates.json` → `history` list, **latest first**. Each day insert one new record at index 0:

```json
{"date": "YYYY-MM-DD",
 "gold": {"24": 125350, "22": 114900, "18": 94010},   // ₹ per 10 g, national indicative, ex-GST
 "silver": 153000,                                     // ₹ per kg
 "usd": 92.42,                                         // ₹ per US$, latest interbank close
 "fuel": {"delhi": [petrol, diesel], "mumbai": [...], "kolkata": [...], "chennai": [...], "bengaluru": [...], "hyderabad": [...]},
 "lpg": {"delhi": 942, ...}}                           // 14.2 kg domestic; changes on the 1st of a month
```

Rules
- Use one consistent source per item each day; cross-check with a second source. Prefer official: oil companies (IOCL/BPCL/HPCL) for fuel and LPG, RBI/PTI interbank close for USD, IBJA/major bullion reports for gold/silver.
- If a value can't be verified today, leave that key out (the site shows the last known value and no change badge).
- Never change older records except to fix a proven error. Keep at most 400 records.
- Then: `python3 build.py` must succeed, then commit "Rates: YYYY-MM-DD" and push to main (Netlify deploys).
