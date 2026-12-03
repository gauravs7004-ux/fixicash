# -*- coding: utf-8 -*-
"""Fixicash (fixicash.com) — daily rates + everyday money tools, Hindi.
python3 build.py  ->  dist/      Rates live in data/rates.json (latest first), updated daily."""
import os, sys, json, shutil, html, time, datetime
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "common"))
import policy as POL, footer as FF

SITE = "https://fixicash.com"; OUT = os.path.join(HERE, "dist"); VER = str(int(time.time()))
E = lambda s: html.escape(str(s), quote=True)
R = json.load(open(os.path.join(HERE, "data", "rates.json"), encoding="utf-8"))
H = R["history"]; L = dict(H[0])
ASOF = {}  # if today's record misses a rate, carry the latest earlier one forward (and remember its date)
for _k in ("gold", "silver", "usd", "fuel", "lpg"):
    if not L.get(_k):
        for _r in H[1:]:
            if _r.get(_k): L[_k] = _r[_k]; ASOF[_k] = _r["date"]; break
for _k in ("fuel", "lpg"):  # a city missing today keeps its last known value, so its page never disappears
    L[_k] = dict(L.get(_k) or {})
    for _r in H[1:]:
        for _c, _v in (_r.get(_k) or {}).items():
            L[_k].setdefault(_c, _v)
MON = ["जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून", "जुलाई", "अगस्त", "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर"]
def hd(d): y, m, dd = d.split("-"); return f"{int(dd)} {MON[int(m)-1]} {y}"
TODAY = L["date"]; TD = hd(TODAY)
CITY = {"delhi": "दिल्ली", "mumbai": "मुंबई", "kolkata": "कोलकाता", "chennai": "चेन्नई", "bengaluru": "बेंगलुरु", "hyderabad": "हैदराबाद",
        "jaipur": "जयपुर", "noida": "नोएडा", "gurugram": "गुरुग्राम", "chandigarh": "चंडीगढ़", "ahmedabad": "अहमदाबाद", "lucknow": "लखनऊ", "patna": "पटना", "pune": "पुणे", "bhopal": "भोपाल",
        "bhubaneswar": "भुवनेश्वर", "thiruvananthapuram": "तिरुवनंतपुरम"}
CITY_EN = {k: k.capitalize() for k in CITY}; CITY_EN["bengaluru"] = "Bengaluru"

def inr(n, d=0):
    neg = n < 0; n = abs(n); s = f"{n:.{d}f}"; a, b = (s.split(".") + [""])[:2]
    if len(a) > 3:
        h, t = a[:-3], a[-3:]; parts = []
        while len(h) > 2: parts.insert(0, h[-2:]); h = h[:-2]
        if h: parts.insert(0, h)
        a = ",".join(parts) + "," + t
    return ("-" if neg else "") + "₹" + a + ("." + b if b else "")

def get(rec, path):
    v = rec
    for k in path:
        if isinstance(v, dict) and k in v: v = v[k]
        elif isinstance(v, list) and isinstance(k, int) and k < len(v): v = v[k]
        else: return None
    return v
def prev(path):
    for rec in H[1:]:
        v = get(rec, path)
        if v is not None: return v, rec["date"]
    return None, None
def chg(path, d=0, unit=""):
    now = get(L, path); p, _ = prev(path)
    if now is None or p is None: return ''
    diff = round(now - p, 2)
    if abs(diff) < 1e-9: return '<span class="ch eq">कोई बदलाव नहीं</span>'
    cls = "up" if diff > 0 else "dn"
    return f'<span class="ch {cls}">{"▲" if diff > 0 else "▼"} {inr(abs(diff), d).replace("₹", "₹" if unit != "x" else "")}</span>'
def series(path, n=10):
    out = []
    for rec in H:
        v = get(rec, path)
        if v is not None: out.append((rec["date"], v))
    return out[:n]

# ---------------- shell ----------------
MARK = ('<svg viewBox="0 0 48 48" width="38" height="38" aria-hidden="true"><defs><linearGradient id="fcg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#F5C451"/><stop offset="1" stop-color="#A16207"/></linearGradient></defs>'
        '<rect width="48" height="48" rx="13" fill="#17130A"/><ellipse cx="24" cy="31" rx="13" ry="5" fill="url(#fcg)"/><rect x="11" y="24" width="26" height="7" fill="url(#fcg)"/><ellipse cx="24" cy="24" rx="13" ry="5" fill="#FDE68A"/>'
        '<ellipse cx="24" cy="19" rx="13" ry="5" fill="url(#fcg)"/><rect x="11" y="13" width="26" height="6" fill="url(#fcg)"/><ellipse cx="24" cy="13" rx="13" ry="5" fill="#FEF3C7"/><text x="24" y="16" text-anchor="middle" font-size="7.5" font-weight="800" fill="#854D0E" font-family="sans-serif">₹</text></svg>')
FAVICON = MARK.replace('width="38" height="38" aria-hidden="true"', 'xmlns="http://www.w3.org/2000/svg"')
LOGO = f'{MARK}<span class="wm"><span>Fixi<b>cash</b></span><small>आज का भाव, सही हिसाब</small></span>'
NAV = [("gold-rate-today/", "सोना"), ("silver-rate-today/", "चाँदी"), ("petrol-price-today/", "पेट्रोल-डीज़ल"), ("lpg-cylinder-price/", "LPG"), ("dollar-rate-today/", "डॉलर"), ("tools/", "टूल्स")]
PAGES = []

def page(p, title, desc, body, ld=(), active=""):
    canon = SITE + "/" + p
    lds = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld)
    nav = "".join(f'<a href="/{u}"{" class=on" if u == active else ""}>{E(t)}</a>' for u, t in NAV)
    foot = FF.render("fixicash", f'<a class="logo" href="/">{LOGO}</a>', "सोना, चाँदी, पेट्रोल, डीज़ल, LPG और डॉलर का आज का भाव, और रोज़ के पैसे के हिसाब वाले मुफ़्त टूल। बिना login, बिना app।",
        [("आज का भाव", [("सोने का भाव", "/gold-rate-today/"), ("चाँदी का भाव", "/silver-rate-today/"), ("पेट्रोल का दाम", "/petrol-price-today/"), ("डीज़ल का दाम", "/diesel-price-today/"), ("LPG सिलेंडर", "/lpg-cylinder-price/"), ("डॉलर रेट", "/dollar-rate-today/")]),
         ("टूल्स", [(t["name"], "/" + t["slug"] + "/") for t in TOOLS])], "hi", note="भाव सूचक हैं; ख़रीद से पहले दुकान/पंप पर पुष्टि करें")
    return f'''<!DOCTYPE html><html lang="hi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}"><link rel="canonical" href="{canon}">
<meta name="robots" content="index,follow,max-image-preview:large"><meta property="og:type" content="website"><meta property="og:site_name" content="Fixicash"><meta property="og:locale" content="hi_IN">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{canon}"><meta property="og:image" content="{SITE}/assets/og.png"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#17130A"><link rel="icon" href="/assets/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/assets/icon-180.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Onest:wght@400;500;600;700;800&family=Anek+Devanagari:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/fc.css?v={VER}">{lds}</head><body>
<header class="top"><div class="wrap"><a class="logo" href="/" aria-label="Fixicash होम">{LOGO}</a><nav class="nav" aria-label="मुख्य menu">{nav}</nav>
<button class="burger" aria-label="Menu" onclick="document.body.classList.toggle('mo')"><span></span><span></span></button></div></header>
<main>{body}</main>{foot}<script src="/assets/fc.js?v={VER}" defer></script></body></html>'''

def write(p, html_):
    PAGES.append(p); d = os.path.join(OUT, p); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(html_)
def crumbs(items):
    h = '<nav class="crumb"><a href="/">होम</a>' + "".join(f' <span>›</span> ' + (f'<a href="/{u}">{E(n)}</a>' if u else f'<span>{E(n)}</span>') for n, u in items) + "</nav>"
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "होम", "item": SITE + "/"}] +
          [{"@type": "ListItem", "position": i + 2, "name": n, **({"item": SITE + "/" + u} if u else {})} for i, (n, u) in enumerate(items)]}
    return h, ld
def hero(title, lead, items, extra=""):
    cr, ld = crumbs(items)
    return f'<section class="hero"><div class="wrap">{cr}<h1>{title}</h1><p class="lead">{lead}</p>{extra}</div></section>', ld
def faq(qs):
    return ('<section class="sec"><div class="wrap narrow"><h2>अक्सर पूछे जाने वाले सवाल</h2>' + "".join(f"<details><summary>{E(q)}</summary><p>{a}</p></details>" for q, a in qs) + "</div></section>",
            {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": html.unescape(a.replace("<b>", "").replace("</b>", ""))}} for q, a in qs]})
UPD = f'<p class="upd"><span class="dot"></span>अपडेट: {TD} · भाव सूचक (indicative) हैं</p>'

# ---------------- tools ----------------
TOOLS = [
 dict(slug="gold-jewellery-price-calculator", name="गहने की कीमत calculator", short="वज़न, कैरेट, मेकिंग चार्ज और 3% GST जोड़कर गहने की असली कीमत।", ico="◈",
      title="Gold Jewellery Price Calculator: गहने की असली कीमत (मेकिंग + GST) | Fixicash", h1="गहने की कीमत calculator",
      lead="आज के भाव पर अपने गहने की पूरी कीमत जानिए: सोने की कीमत, मेकिंग चार्ज और 3% GST अलग-अलग।"),
 dict(slug="budget-planner", name="महीने का बजट planner", short="50-30-20 नियम से कमाई को ज़रूरत, शौक़ और बचत में बाँटिए।", ico="₹",
      title="Monthly Budget Planner हिंदी में: 50-30-20 नियम से बजट बनाएँ | Fixicash", h1="महीने का बजट planner",
      lead="अपनी कमाई डालिए, हम बताएँगे कितना ज़रूरी खर्च, कितना शौक़ और कितनी बचत होनी चाहिए, और आप अभी कहाँ हैं।"),
 dict(slug="bill-split-calculator", name="बिल बाँटो", short="Trip, पार्टी या flatmates का खर्च: किसने कितना दिया, किसे कितना लौटाना है।", ico="⇄",
      title="Bill Split Calculator: trip और flatmates का खर्च बराबर बाँटें | Fixicash", h1="बिल बाँटो: किसे कितना देना है",
      lead="हर किसी ने जितना खर्च किया वह लिखिए। हम सबसे कम लेन-देन में हिसाब बराबर कर देंगे।"),
 dict(slug="discount-calculator", name="छूट calculator", short="% छूट, extra छूट और GST के बाद असली कीमत और बचत।", ico="%",
      title="Discount Calculator: छूट के बाद असली कीमत और बचत | Fixicash", h1="छूट calculator",
      lead="MRP और छूट डालिए। Extra छूट (जैसे 40% + 10%) भी ठीक से जोड़ते हैं, सीधा 50% नहीं।"),
 dict(slug="unit-price-calculator", name="कौन सा पैक सस्ता", short="अलग-अलग साइज़ के पैक: प्रति kg / लीटर / पीस कौन सा सस्ता है।", ico="⚖",
      title="Unit Price Calculator: कौन सा पैक सस्ता है? प्रति kg/लीटर कीमत | Fixicash", h1="कौन सा पैक सस्ता है?",
      lead="1 kg का पैक ₹220 या 5 kg का ₹1,050? प्रति kg कीमत निकालकर सबसे सस्ता पैक बताते हैं।"),
 dict(slug="trip-fuel-cost-calculator", name="सफ़र का पेट्रोल ख़र्च", short="दूरी, माइलेज और आज के भाव से trip का fuel ख़र्च और प्रति व्यक्ति हिस्सा।", ico="⛽",
      title="Trip Fuel Cost Calculator: सफ़र में पेट्रोल-डीज़ल कितना लगेगा | Fixicash", h1="सफ़र का पेट्रोल-डीज़ल ख़र्च",
      lead="कितने km जाना है, गाड़ी का माइलेज और शहर चुनिए। आज के भाव से पूरा ख़र्च, आना-जाना और प्रति व्यक्ति।"),
 dict(slug="emi-vs-cash", name="EMI लें या कैश दें", short="No-cost EMI या कैश छूट: असल में कौन सा सस्ता पड़ता है।", ico="⧗",
      title="EMI vs Cash: no-cost EMI या कैश छूट, कौन सस्ता? | Fixicash", h1="EMI लें या कैश दें?",
      lead="No-cost EMI में भी processing fee और GST लगता है, और कैश पर अक्सर छूट मिलती है। असली फ़र्क ₹ में देखिए।"),
]

def tool_card(t): return f'<a class="tc" href="/{t["slug"]}/"><span class="ti">{t["ico"]}</span><b>{E(t["name"])}</b><span>{E(t["short"])}</span></a>'

def tool_body(t):
    s = t["slug"]
    if s == "gold-jewellery-price-calculator":
        return f'''<div class="calc" data-tool="jewel" data-r24="{L["gold"]["24"]}" data-r22="{L["gold"]["22"]}" data-r18="{L["gold"]["18"]}">
<div class="fields"><label>वज़न (ग्राम)<input type="number" inputmode="decimal" id="jw" value="10" min="0" step="0.01"></label>
<label>कैरेट<select id="jk"><option value="22" selected>22K (गहने)</option><option value="24">24K (सिक्का/बिस्किट)</option><option value="18">18K</option></select></label>
<label>सोने का भाव (प्रति 10 ग्राम)<input type="number" id="jr" value="{L["gold"]["22"]}"></label>
<label>मेकिंग चार्ज<span class="row2"><input type="number" id="jm" value="12" step="0.5"><select id="jmt"><option value="pct">% में</option><option value="pg">₹ प्रति ग्राम</option></select></span></label>
<label>हॉलमार्क चार्ज (₹)<input type="number" id="jh" value="45"></label></div>
<div class="out" id="jout"></div></div>
<p class="note">GST: सोने की कीमत + मेकिंग चार्ज पर 3%। कई दुकानें मेकिंग पर अलग GST भी लिखती हैं; बिल में देख लें। पुराना सोना बेचते समय दुकान वज़न और शुद्धता के हिसाब से कटौती करती है।</p>'''
    if s == "budget-planner":
        return '''<div class="calc" data-tool="budget"><div class="fields"><label>महीने की कमाई (हाथ में)<input type="number" id="bi" value="50000"></label>
<label>किराया / EMI<input type="number" id="b1" value="15000"></label><label>राशन, बिल, आना-जाना<input type="number" id="b2" value="10000"></label>
<label>बाहर खाना, shopping, घूमना<input type="number" id="b3" value="8000"></label><label>अभी हर महीने बचत / SIP<input type="number" id="b4" value="5000"></label></div>
<div class="out" id="bout"></div></div>'''
    if s == "bill-split-calculator":
        return '''<div class="calc" data-tool="split"><div id="sp-rows"></div><button class="btn line" id="sp-add" type="button">+ एक और व्यक्ति</button><div class="out" id="sout"></div></div>'''
    if s == "discount-calculator":
        return '''<div class="calc" data-tool="disc"><div class="fields"><label>MRP / कीमत (₹)<input type="number" id="dm" value="2999"></label><label>छूट (%)<input type="number" id="d1" value="40"></label>
<label>Extra छूट (%) <small>(अगर है)</small><input type="number" id="d2" value="10"></label><label>Coupon / flat छूट (₹)<input type="number" id="d3" value="0"></label></div><div class="out" id="dout"></div></div>'''
    if s == "unit-price-calculator":
        return '''<div class="calc" data-tool="unit"><div id="up-rows"></div><button class="btn line" id="up-add" type="button">+ एक और पैक</button><div class="out" id="uout"></div></div>'''
    if s == "trip-fuel-cost-calculator":
        opts = "".join(f'<option value="{k}" data-p="{v[0]}" data-d="{v[1]}"{" selected" if k == "delhi" else ""}>{CITY[k]}</option>' for k, v in L["fuel"].items())
        return f'''<div class="calc" data-tool="trip"><div class="fields"><label>दूरी (एक तरफ़, km)<input type="number" id="tk" value="250"></label><label>माइलेज (km प्रति लीटर)<input type="number" id="tm" value="15"></label>
<label>Fuel<select id="tf"><option value="p">पेट्रोल</option><option value="d">डीज़ल</option></select></label><label>शहर (आज का भाव)<select id="tc">{opts}</select></label>
<label>लोग<input type="number" id="tp" value="4" min="1"></label><label>Toll + parking (₹)<input type="number" id="tt" value="0"></label></div><div class="out" id="tout"></div></div>'''
    if s == "emi-vs-cash":
        return '''<div class="calc" data-tool="emi"><div class="fields"><label>सामान की कीमत (₹)<input type="number" id="ep" value="60000"></label><label>कैश/UPI पर छूट (₹)<input type="number" id="ec" value="3000"></label>
<label>EMI महीने<input type="number" id="en" value="6"></label><label>Processing fee (₹)<input type="number" id="ef" value="199"></label>
<label>ब्याज दर (% सालाना) <small>no-cost में भी bank लगाता है</small><input type="number" id="er" value="15"></label></div><div class="out" id="eout"></div></div>
<p class="note">No-cost EMI में दुकान ब्याज के बराबर छूट देती है, पर उस ब्याज पर 18% GST और processing fee आपको देनी पड़ती है। कैश पर मिलने वाली छूट भी आप छोड़ते हैं।</p>'''
    return ""

TOOL_FAQ = {
 "gold-jewellery-price-calculator": [("22 कैरेट और 24 कैरेट में क्या फ़र्क है?", "24 कैरेट लगभग शुद्ध (99.9%) सोना है, जो सिक्कों और बिस्किट में आता है। गहने ज़्यादातर 22 कैरेट (91.6%) के बनते हैं, क्योंकि शुद्ध सोना बहुत मुलायम होता है।"),
     ("मेकिंग चार्ज कितना होता है?", "आम तौर पर 8% से 25% तक, डिज़ाइन के हिसाब से। मशीन से बने सादे गहनों पर कम, हाथ की बारीक कारीगरी पर ज़्यादा। मोलभाव की गुंजाइश यहीं होती है।"),
     ("गहने पर कितना GST लगता है?", "सोने की कीमत और मेकिंग चार्ज पर कुल 3% GST।"),
     ("हॉलमार्क क्यों ज़रूरी है?", "BIS हॉलमार्क (HUID नंबर के साथ) बताता है कि सोना उतने कैरेट का ही है जितना लिखा है। बिना हॉलमार्क गहना न ख़रीदें।")],
}

def build_tools():
    hero_, crld = hero("पैसे के रोज़ के हिसाब, एक जगह", "गहने की कीमत से लेकर बजट, बिल बाँटने और सफ़र के fuel ख़र्च तक। सब मुफ़्त, आपके फ़ोन में ही।", [("टूल्स", None)])
    write("tools/", page("tools/", "पैसे के हिसाब वाले मुफ़्त Calculators | Fixicash", "गहने की कीमत, महीने का बजट, बिल बाँटना, छूट, कौन सा पैक सस्ता, trip fuel ख़र्च, EMI या कैश: रोज़ के पैसे के हिसाब के मुफ़्त टूल।",
        hero_ + f'<section class="sec"><div class="wrap"><div class="tgrid">{"".join(tool_card(t) for t in TOOLS)}</div></div></section>', ld=[crld], active="tools/"))
    for t in TOOLS:
        h, crld = hero(E(t["h1"]), E(t["lead"]), [("टूल्स", "tools/"), (t["name"], None)])
        fq = TOOL_FAQ.get(t["slug"], [])
        fh, fld = faq(fq) if fq else ("", None)
        others = [x for x in TOOLS if x is not t][:3]
        app = {"@context": "https://schema.org", "@type": "WebApplication", "name": t["name"], "applicationCategory": "FinanceApplication", "operatingSystem": "Any", "inLanguage": "hi-IN", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "INR"}, "url": SITE + "/" + t["slug"] + "/"}
        body = h + f'<section class="sec"><div class="wrap narrow">{tool_body(t)}<p class="priv">🔒 सारा हिसाब आपके फ़ोन/कंप्यूटर में होता है। कुछ भी कहीं भेजा या सेव नहीं होता।</p></div></section>' + fh + \
            f'<section class="sec alt"><div class="wrap"><h2>और टूल्स</h2><div class="tgrid">{"".join(tool_card(x) for x in others)}</div></div></section>'
        write(t["slug"] + "/", page(t["slug"] + "/", t["title"], t["lead"], body, ld=[x for x in (crld, app, fld) if x], active="tools/"))

# ---------------- rate blocks ----------------
def tile(label, val, unit, ch, href, sub=""):
    return f'<a class="tile" href="/{href}"><span class="tl">{E(label)}</span><b class="num">{val}</b><span class="tu">{E(unit)}</span>{ch}{f"<small>{E(sub)}</small>" if sub else ""}</a>'
def hist_table(rows_html, heads):
    return f'<div class="tw"><table class="t"><thead><tr>{"".join(f"<th>{h}</th>" for h in heads)}</tr></thead><tbody>{rows_html}</tbody></table></div>'

def gold_tables():
    g = L["gold"]
    rows = "".join(f'<tr><td>{w} ग्राम</td>' + "".join(f'<td class="num">{inr(g[k] * w / 10)}</td>' for k in ("24", "22", "18")) + "</tr>" for w in (1, 8, 10, 100))
    hist = "".join(f'<tr><td>{hd(d)}</td><td class="num">{inr(v)}</td><td class="num">{inr(get(rec, ["gold", "22"]) or 0) if get(rec, ["gold", "22"]) else "—"}</td></tr>'
                   for rec in H for d, v in [(rec["date"], get(rec, ["gold", "24"]))] if v)
    return rows, hist

def build_home():
    g = L["gold"]; f = L["fuel"]; lp = L.get("lpg", {})
    tiles = (tile("सोना 24K", inr(g["24"]), "प्रति 10 ग्राम", chg(["gold", "24"]), "gold-rate-today/") +
             tile("सोना 22K", inr(g["22"]), "प्रति 10 ग्राम", chg(["gold", "22"]), "gold-rate-today/", "गहनों वाला") +
             (tile("चाँदी", inr(L["silver"]), "प्रति kg" + (f" · {hd(ASOF['silver'])} का" if "silver" in ASOF else ""), "" if "silver" in ASOF else chg(["silver"]), "silver-rate-today/") if L.get("silver") else "") +
             tile("पेट्रोल · दिल्ली", inr(f["delhi"][0], 2), "प्रति लीटर", chg(["fuel", "delhi", 0], 2), "petrol-price-today/") +
             tile("डीज़ल · दिल्ली", inr(f["delhi"][1], 2), "प्रति लीटर", chg(["fuel", "delhi", 1], 2), "diesel-price-today/") +
             (tile("LPG · दिल्ली", inr(lp["delhi"], 2 if lp["delhi"] % 1 else 0), "14.2 kg सिलेंडर", '<span class="ch eq">महीने की 1 तारीख़ को बदलता है</span>', "lpg-cylinder-price/") if lp.get("delhi") else "") +
             tile("डॉलर", "₹" + f'{L["usd"]:.2f}', "1 US डॉलर", chg(["usd"], 2), "dollar-rate-today/"))
    fuel_rows = "".join(f'<tr><td><a href="/petrol-price-today/{c}/">{CITY[c]}</a></td><td class="num">{inr(v[0], 2)}</td><td class="num">{inr(v[1], 2)}</td></tr>' for c, v in f.items())
    qs = [("सोने का भाव रोज़ क्यों बदलता है?", "भारत में सोने का भाव अंतरराष्ट्रीय बाज़ार के भाव, डॉलर-रुपये की दर, import duty और माँग से तय होता है। इसलिए यह हर दिन, कई बार दिन में भी बदलता है।"),
          ("पेट्रोल-डीज़ल का भाव कब बदलता है?", "सरकारी तेल कंपनियाँ (IOCL, BPCL, HPCL) रोज़ सुबह 6 बजे नया भाव जारी करती हैं। अलग-अलग राज्यों में VAT अलग होने से शहरों के भाव अलग होते हैं।"),
          ("LPG सिलेंडर का भाव कब बदलता है?", "घरेलू (14.2 kg) और commercial (19 kg) सिलेंडर के भाव आम तौर पर हर महीने की 1 तारीख़ को तय होते हैं।"),
          ("Fixicash पर भाव कहाँ से आते हैं?", "हम सरकारी तेल कंपनियों, बाज़ार के bullion भाव और RBI/interbank दरों से रोज़ भाव मिलाते हैं। ये सूचक भाव हैं; ख़रीद से पहले दुकान या पंप पर पुष्टि करें।")]
    fh, fld = faq(qs)
    body = f'''<section class="hero home"><div class="wrap"><p class="kick">आज का भाव · {TD}</p><h1>सोना, पेट्रोल, LPG और डॉलर:<br><span>आज का भाव एक नज़र में</span></h1>
<p class="lead">हर सुबह अपडेट। साथ में गहने की असली कीमत, बजट और सफ़र के ख़र्च जैसे रोज़ के हिसाब।</p>
<div class="tiles">{tiles}</div>{UPD}</div></section>
<section class="sec"><div class="wrap two"><div><div class="sh"><h2>आज सोने का भाव</h2><a class="more" href="/gold-rate-today/">पूरा देखें →</a></div>{hist_table(gold_tables()[0], ["वज़न", "24 कैरेट", "22 कैरेट", "18 कैरेट"])}</div>
<div><div class="sh"><h2>पेट्रोल-डीज़ल, बड़े शहर</h2><a class="more" href="/petrol-price-today/">सारे शहर →</a></div>{hist_table(fuel_rows, ["शहर", "पेट्रोल", "डीज़ल"])}</div></div></section>
<section class="sec alt"><div class="wrap"><div class="sh"><h2>रोज़ के पैसे के हिसाब</h2><a class="more" href="/tools/">सारे टूल्स →</a></div><div class="tgrid">{"".join(tool_card(t) for t in TOOLS)}</div></div></section>
{fh}'''
    org = {"@context": "https://schema.org", "@type": "Organization", "name": "Fixicash", "url": SITE, "logo": SITE + "/assets/icon-180.png", "parentOrganization": {"@type": "Organization", "name": "Fixikit", "url": "https://fixikit.com"}}
    web = {"@context": "https://schema.org", "@type": "WebSite", "name": "Fixicash", "url": SITE, "inLanguage": "hi-IN"}
    write("", page("", f"आज का सोना, चाँदी, पेट्रोल, डीज़ल, LPG और डॉलर भाव ({TD}) | Fixicash",
        f"आज {TD} का सोने (24K, 22K), चाँदी, पेट्रोल-डीज़ल, LPG सिलेंडर और डॉलर का भाव एक जगह, हिंदी में। साथ में गहने की कीमत, बजट और trip fuel calculator।", body, ld=[org, web, fld]))

def build_gold():
    g = L["gold"]; rows, hist = gold_tables()
    ex = (f'<div class="tiles s3">{tile("24 कैरेट", inr(g["24"]), "प्रति 10 ग्राम", chg(["gold", "24"]), "gold-rate-today/", "सिक्का / बिस्किट")}'
          f'{tile("22 कैरेट", inr(g["22"]), "प्रति 10 ग्राम", chg(["gold", "22"]), "gold-rate-today/", "गहने")}{tile("18 कैरेट", inr(g["18"]), "प्रति 10 ग्राम", chg(["gold", "18"]), "gold-rate-today/", "हीरे के गहने")}</div>{UPD}')
    h, crld = hero(f"आज सोने का भाव ({TD})", "24, 22 और 18 कैरेट सोने का भाव, बिना GST। गहने ख़रीदने से पहले मेकिंग चार्ज और 3% GST भी जोड़ें।", [("सोने का भाव", None)], ex)
    qs = [("आज 22 कैरेट सोने का भाव क्या है?", f"{TD} को 22 कैरेट सोने का सूचक भाव <b>{inr(g['22'])}</b> प्रति 10 ग्राम है (GST और मेकिंग चार्ज अलग)।"),
          ("आज 24 कैरेट सोने का भाव क्या है?", f"{TD} को 24 कैरेट सोने का सूचक भाव <b>{inr(g['24'])}</b> प्रति 10 ग्राम है।"),
          ("दुकान पर भाव अलग क्यों होता है?", "हर शहर और दुकान का भाव थोड़ा अलग होता है: local tax, transport, दुकान का margin। ऊपर से मेकिंग चार्ज और 3% GST जुड़ता है।"),
          ("सोना ख़रीदने का सबसे सस्ता तरीक़ा क्या है?", "सिर्फ़ निवेश के लिए सिक्के/बिस्किट (कम मेकिंग) या Gold ETF/mutual fund बेहतर हैं। गहनों पर मेकिंग चार्ज बिकते समय वापस नहीं मिलता।")]
    fh, fld = faq(qs)
    body = h + f'''<section class="sec"><div class="wrap two"><div><h2>वज़न के हिसाब से आज का भाव</h2>{hist_table(rows, ["वज़न", "24 कैरेट", "22 कैरेट", "18 कैरेट"])}</div>
<div><h2>पिछले दिनों का भाव (10 ग्राम)</h2>{hist_table(hist, ["तारीख़", "24 कैरेट", "22 कैरेट"])}<p class="note">रोज़ के भाव जुड़ते जाएँगे; महीने भर का chart यहीं दिखेगा।</p></div></div></section>
<section class="sec alt"><div class="wrap narrow"><h2>गहने की असली कीमत निकालिए</h2><p>दुकान पर बिल में तीन चीज़ें जुड़ती हैं: सोने की कीमत (वज़न × भाव), मेकिंग चार्ज और 3% GST। <a href="/gold-jewellery-price-calculator/">गहने की कीमत calculator</a> से पहले ही हिसाब लगा लीजिए।</p>
{tool_body(TOOLS[0])}</div></section>{fh}'''
    write("gold-rate-today/", page("gold-rate-today/", f"Gold Rate Today: आज सोने का भाव 24K, 22K ({TD}) | Fixicash",
        f"आज {TD} को 24 कैरेट सोना {inr(g['24'])} और 22 कैरेट {inr(g['22'])} प्रति 10 ग्राम। 1, 8, 10, 100 ग्राम का भाव, पिछले दिनों का भाव और गहने की कीमत calculator।", body, ld=[crld, fld], active="gold-rate-today/"))

def build_silver():
    s = L.get("silver")
    if not s: return
    rows = "".join(f'<tr><td>{w}</td><td class="num">{inr(s * k)}</td></tr>' for w, k in (("10 ग्राम", .01), ("100 ग्राम", .1), ("1 kg", 1)))
    hist = "".join(f'<tr><td>{hd(r["date"])}</td><td class="num">{inr(r["silver"])}</td></tr>' for r in H if r.get("silver"))
    SD = hd(ASOF["silver"]) if "silver" in ASOF else TD
    h, crld = hero(f"चाँदी का भाव ({SD})", "चाँदी (999 शुद्धता) का सूचक भाव, बिना GST।", [("चाँदी का भाव", None)],
                   f'<div class="tiles s3">{tile("चाँदी", inr(s), "प्रति kg" + (f" · {hd(ASOF['silver'])} का" if "silver" in ASOF else ""), "" if "silver" in ASOF else chg(["silver"]), "silver-rate-today/")}{tile("चाँदी", inr(s / 100), "प्रति 10 ग्राम", "", "silver-rate-today/")}</div>{UPD}')
    qs = [("आज चाँदी का भाव क्या है?", f"{TD} को चाँदी का सूचक भाव <b>{inr(s)}</b> प्रति kg, यानी लगभग {inr(s / 100)} प्रति 10 ग्राम है।"),
          ("चाँदी पर कितना GST लगता है?", "चाँदी और चाँदी के गहनों पर 3% GST लगता है, गहनों पर मेकिंग चार्ज अलग।")]
    fh, fld = faq(qs)
    write("silver-rate-today/", page("silver-rate-today/", f"Silver Rate Today: आज चाँदी का भाव प्रति kg ({TD}) | Fixicash",
        f"आज {TD} को चाँदी {inr(s)} प्रति kg। 10 ग्राम, 100 ग्राम, 1 kg का भाव और पिछले दिनों का भाव।",
        h + f'<section class="sec"><div class="wrap two"><div><h2>वज़न के हिसाब से</h2>{hist_table(rows, ["वज़न", "भाव"])}</div><div><h2>पिछले दिनों का भाव (1 kg)</h2>{hist_table(hist, ["तारीख़", "भाव"])}</div></div></section>{fh}', ld=[crld, fld], active="silver-rate-today/"))

def build_fuel(kind):
    i = 0 if kind == "petrol" else 1; nm = "पेट्रोल" if kind == "petrol" else "डीज़ल"; slug = f"{kind}-price-today/"
    f = L["fuel"]
    rows = "".join(f'<tr><td><a href="/{slug}{c}/">{CITY[c]}</a></td><td class="num">{inr(v[i], 2)}</td><td>{chg(["fuel", c, i], 2)}</td></tr>' for c, v in f.items())
    h, crld = hero(f"आज {nm} का दाम ({TD})", f"बड़े शहरों में {nm} का प्रति लीटर भाव। सरकारी तेल कंपनियाँ रोज़ सुबह 6 बजे भाव जारी करती हैं।", [(f"{nm} का दाम", None)],
                   f'<div class="tiles s3">{"".join(tile(CITY[c], inr(v[i], 2), "प्रति लीटर", chg(["fuel", c, i], 2), f"{slug}{c}/") for c, v in list(f.items())[:3])}</div>{UPD}')
    qs = [(f"{nm} हर शहर में अलग क्यों है?", f"{nm} की क़ीमत में केंद्र की excise duty, राज्य का VAT, dealer commission और ढुलाई शामिल है। हर राज्य का VAT अलग है, इसलिए भाव अलग।"),
          (f"{nm} का भाव कौन तय करता है?", "IOCL, BPCL और HPCL जैसी सरकारी तेल कंपनियाँ कच्चे तेल के अंतरराष्ट्रीय भाव और डॉलर-रुपये की दर के आधार पर।")]
    fh, fld = faq(qs)
    other = "diesel" if kind == "petrol" else "petrol"
    body = h + f'''<section class="sec"><div class="wrap narrow"><h2>शहर के हिसाब से आज का {nm}</h2>{hist_table(rows, ["शहर", "प्रति लीटर", "कल से"])}
<p class="note"><a href="/{other}-price-today/">{"डीज़ल" if kind == "petrol" else "पेट्रोल"} का दाम देखें</a> · <a href="/trip-fuel-cost-calculator/">सफ़र का fuel ख़र्च निकालें</a></p></div></section>{fh}'''
    write(slug, page(slug, f"{'Petrol' if kind == 'petrol' else 'Diesel'} Price Today: आज {nm} का दाम ({TD}) | Fixicash",
        f"आज {TD} को दिल्ली में {nm} {inr(f['delhi'][i], 2)}, मुंबई {inr(f['mumbai'][i], 2)} प्रति लीटर। सारे बड़े शहरों का भाव और कल से बदलाव।", body, ld=[crld, fld], active="petrol-price-today/"))
    for c, v in f.items():
        hist = "".join(f'<tr><td>{hd(r["date"])}</td><td class="num">{inr(r["fuel"][c][i], 2)}</td></tr>' for r in H if get(r, ["fuel", c]))
        h, crld = hero(f"{CITY[c]} में आज {nm} का दाम", f"{CITY[c]} में {TD} को {nm} {inr(v[i], 2)} प्रति लीटर।", [(f"{nm} का दाम", slug), (CITY[c], None)],
                       f'<div class="tiles s3">{tile(nm, inr(v[i], 2), "प्रति लीटर", chg(["fuel", c, i], 2), f"{slug}{c}/")}{tile("पेट्रोल" if i else "डीज़ल", inr(v[1 - i], 2), "प्रति लीटर", chg(["fuel", c, 1 - i], 2), f"{other}-price-today/{c}/")}</div>{UPD}')
        qs = [(f"{CITY[c]} में आज {nm} का भाव क्या है?", f"{TD} को {CITY[c]} में {nm} <b>{inr(v[i], 2)}</b> प्रति लीटर है।"),
              (f"{CITY[c]} में 1 टंकी (40 लीटर) {nm} कितने का?", f"आज के भाव पर 40 लीटर {nm} लगभग <b>{inr(v[i] * 40)}</b> का है।")]
        fh, fld = faq(qs)
        write(f"{slug}{c}/", page(f"{slug}{c}/", f"{CITY_EN[c]} {'Petrol' if kind == 'petrol' else 'Diesel'} Price Today: {CITY[c]} में {nm} का दाम ({TD}) | Fixicash",
            f"{CITY[c]} में आज {TD} को {nm} {inr(v[i], 2)} प्रति लीटर। पिछले दिनों का भाव और सफ़र का fuel ख़र्च calculator।",
            h + f'<section class="sec"><div class="wrap narrow"><h2>{CITY[c]}: पिछले दिनों का {nm}</h2>{hist_table(hist, ["तारीख़", "प्रति लीटर"])}<p class="note"><a href="/trip-fuel-cost-calculator/">{CITY[c]} के भाव से सफ़र का ख़र्च निकालें →</a></p><h2>दूसरे शहरों में {nm}</h2><p class="chips">{" · ".join(f'<a href="/{slug}{o}/">{CITY[o]}</a>' for o in f if o != c)}</p></div></section>{fh}', ld=[crld, fld], active="petrol-price-today/"))

def build_lpg():
    lp = L.get("lpg")
    if not lp: return
    rows = "".join(f'<tr><td><a href="/lpg-cylinder-price/{c}/">{CITY[c]}</a></td><td class="num">{inr(v, 2 if v % 1 else 0)}</td></tr>' for c, v in lp.items())
    h, crld = hero("LPG सिलेंडर का भाव", "14.2 kg घरेलू सिलेंडर का भाव, शहर के हिसाब से। भाव आम तौर पर हर महीने की 1 तारीख़ को तय होते हैं।", [("LPG सिलेंडर", None)],
                   f'<div class="tiles s3">{"".join(tile(CITY[c], inr(lp[c], 2 if lp[c] % 1 else 0), "14.2 kg सिलेंडर", "", "lpg-cylinder-price/") for c in ("delhi", "mumbai", "kolkata") if c in lp)}</div>{UPD}')
    qs = [("दिल्ली में LPG सिलेंडर कितने का है?", f"दिल्ली में 14.2 kg घरेलू सिलेंडर <b>{inr(lp.get('delhi', 0), 0)}</b> का है।"),
          ("उज्ज्वला योजना में सिलेंडर कितना सस्ता है?", "प्रधानमंत्री उज्ज्वला योजना के लाभार्थियों को हर सिलेंडर पर सरकारी subsidy मिलती है, जो सीधे bank खाते में आती है। राशि समय-समय पर बदलती है; अपनी gas agency से पुष्टि करें।")]
    fh, fld = faq(qs)
    write("lpg-cylinder-price/", page("lpg-cylinder-price/", "LPG Cylinder Price Today: 14.2 kg गैस सिलेंडर का भाव, शहर अनुसार | Fixicash",
        f"14.2 kg घरेलू LPG सिलेंडर का भाव: दिल्ली {inr(lp.get('delhi', 0), 0)}, मुंबई, कोलकाता, चेन्नई समेत बड़े शहर। भाव कब बदलता है, उज्ज्वला subsidy।",
        h + f'<section class="sec"><div class="wrap narrow"><h2>शहर के हिसाब से (14.2 kg)</h2>{hist_table(rows, ["शहर", "भाव"])}</div></section>{fh}', ld=[crld, fld], active="lpg-cylinder-price/"))

def build_lpg_cities():
    lp = L.get("lpg") or {}
    for c, v in lp.items():
        p = f"lpg-cylinder-price/{c}/"; val = inr(v, 2 if v % 1 else 0)
        hist = "".join(f'<tr><td>{hd(r["date"])}</td><td class="num">{inr(r["lpg"][c], 2 if r["lpg"][c] % 1 else 0)}</td></tr>' for r in H if get(r, ["lpg", c]))
        h, crld = hero(f"{CITY[c]} में LPG सिलेंडर का भाव", f"{CITY[c]} में 14.2 kg घरेलू गैस सिलेंडर {val} का है ({TD})।", [("LPG सिलेंडर", "lpg-cylinder-price/"), (CITY[c], None)],
                       f'<div class="tiles s3">{tile("14.2 kg सिलेंडर", val, CITY[c], "", p)}</div>{UPD}')
        qs = [(f"{CITY[c]} में गैस सिलेंडर कितने का है?", f"{TD} को {CITY[c]} में 14.2 kg घरेलू LPG सिलेंडर <b>{val}</b> का है।"),
              ("सिलेंडर का भाव कब बदलता है?", "तेल कंपनियाँ आम तौर पर हर महीने की 1 तारीख़ को LPG का भाव तय करती हैं। बीच में बदलाव कम होता है।")]
        fh, fld = faq(qs)
        others = " · ".join(f'<a href="/lpg-cylinder-price/{o}/">{CITY[o]}</a>' for o in lp if o != c)
        write(p, page(p, f"{CITY_EN[c]} LPG Cylinder Price Today: {CITY[c]} में गैस सिलेंडर का भाव ({TD}) | Fixicash",
            f"{CITY[c]} में आज 14.2 kg घरेलू LPG सिलेंडर {val} का। पिछले भाव, कब बदलता है और दूसरे शहरों का भाव।",
            h + f'<section class="sec"><div class="wrap narrow"><h2>{CITY[c]}: पिछले भाव</h2>{hist_table(hist, ["तारीख़", "14.2 kg"])}<h2>दूसरे शहरों में सिलेंडर</h2><p class="chips">{others}</p></div></section>{fh}', ld=[crld, fld], active="lpg-cylinder-price/"))

def build_usd():
    u = L["usd"]
    hist = "".join(f'<tr><td>{hd(r["date"])}</td><td class="num">₹{r["usd"]:.2f}</td></tr>' for r in H if r.get("usd"))
    h, crld = hero(f"आज डॉलर का भाव ({TD})", "1 US डॉलर कितने रुपये का: interbank बाज़ार का बंद भाव। Bank और forex card पर भाव थोड़ा ज़्यादा लगता है।", [("डॉलर रेट", None)],
                   f'<div class="tiles s3">{tile("1 डॉलर", "₹" + f"{u:.2f}", "रुपये", chg(["usd"], 2), "dollar-rate-today/")}</div>{UPD}')
    conv = f'''<div class="calc" data-tool="fx" data-rate="{u}"><div class="fields"><label>डॉलर ($)<input type="number" id="fu" value="100"></label><label>रुपये (₹)<input type="number" id="fr" value="{round(u * 100, 2)}"></label>
<label>Bank/card markup (%)<input type="number" id="fm" value="3.5" step="0.1"></label></div><div class="out" id="fout"></div></div>'''
    qs = [("आज 1 डॉलर कितने रुपये का है?", f"{TD} के आस-पास interbank बाज़ार में 1 US डॉलर लगभग <b>₹{u:.2f}</b> का रहा।"),
          ("विदेश में card से ख़र्च पर कितना ज़्यादा लगता है?", "ज़्यादातर credit/debit cards 2% से 3.5% forex markup और उस पर 18% GST लेते हैं। कम markup वाले cards से यह बचत हो सकती है।")]
    fh, fld = faq(qs)
    write("dollar-rate-today/", page("dollar-rate-today/", f"Dollar Rate Today: आज 1 डॉलर कितने रुपये का ({TD}) | Fixicash",
        f"आज 1 US डॉलर लगभग ₹{u:.2f}। डॉलर-रुपया converter, card पर forex markup का असली ख़र्च और पिछले दिनों का भाव।",
        h + f'<section class="sec"><div class="wrap two"><div><h2>डॉलर ↔ रुपया</h2>{conv}</div><div><h2>पिछले दिनों का भाव</h2>{hist_table(hist, ["तारीख़", "1 डॉलर"])}</div></div></section>{fh}', ld=[crld, fld], active="dollar-rate-today/"))

def build_legal():
    def simple(p, title, h1, inner):
        h, crld = hero(E(h1), "", [(h1, None)])
        write(p, page(p, title + " | Fixicash", h1 + " — Fixicash", h + f'<section class="sec"><div class="wrap narrow prose">{inner}</div></section>', ld=[crld]))
    simple("about/", "हमारे बारे में", "हमारे बारे में", "<p>Fixicash, Fixikit परिवार की website है। यहाँ रोज़ सुबह सोना, चाँदी, पेट्रोल, डीज़ल, LPG और डॉलर का भाव हिंदी में मिलता है, साथ में रोज़ के पैसे के हिसाब वाले मुफ़्त टूल।</p><p>हम कोई bank, jeweller या तेल कंपनी नहीं हैं। भाव सूचक हैं; ख़रीद से पहले दुकान या पंप पर पुष्टि करें।</p>")
    simple("privacy-policy/", "प्राइवेसी पॉलिसी", "प्राइवेसी पॉलिसी", f"<p><b>अपडेट:</b> {TD}</p><p>Fixicash पर कोई login नहीं है। Calculators में डाली गई जानकारी आपके browser में ही रहती है; हमारे server पर नहीं जाती।</p><p>Website के आँकड़ों (कितने लोग आए) और विज्ञापन के लिए cookies इस्तेमाल हो सकती हैं। सवाल हों तो contact@fixikit.com पर लिखें।</p>")
    simple("terms/", "नियम और शर्तें", "नियम और शर्तें", "<p>Fixicash पर दिए भाव और हिसाब सिर्फ़ जानकारी के लिए हैं। ये निवेश या ख़रीद की सलाह नहीं हैं। असली भाव दुकान, पंप या bank के हिसाब से अलग हो सकते हैं। इस जानकारी के इस्तेमाल से हुए किसी नुक़सान के लिए Fixicash ज़िम्मेदार नहीं है।</p>")
    for slug, (h1, desc, inner) in POL.pages("fixicash", "contact@fixikit.com").items():
        h, crld = hero(E(h1), "", [(h1, None)])
        write(slug + "/", page(slug + "/", h1 + " | Fixicash", desc, h + f'<section class="sec"><div class="wrap narrow prose">{inner}</div></section>', ld=[crld]))

def assets():
    a = os.path.join(OUT, "assets"); os.makedirs(a, exist_ok=True)
    for f in ("fc.css", "fc.js"): shutil.copy(os.path.join(HERE, "assets", f), a)
    for f in ("og.png", "icon-180.png"):
        src = os.path.join(HERE, "assets", f)
        if os.path.exists(src): shutil.copy(src, a)
    open(os.path.join(a, "favicon.svg"), "w").write(FAVICON)
    shutil.copy(os.path.join(HERE, "data", "rates.json"), os.path.join(OUT, "rates.json"))

def seo():
    urls = "".join(f"<url><loc>{SITE}/{p}</loc><lastmod>{TODAY}</lastmod></url>" for p in PAGES)
    open(os.path.join(OUT, "sitemap.xml"), "w").write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
    open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    open(os.path.join(OUT, "_headers"), "w").write("/assets/*\n  Cache-Control: public, max-age=31536000, immutable\n/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  Strict-Transport-Security: max-age=31536000\n")
    open(os.path.join(OUT, "_redirects"), "w").write("https://www.fixicash.com/* https://fixicash.com/:splat 301!\n")
    nf = page("404/", "पेज नहीं मिला | Fixicash", "यह पेज नहीं मिला।", '<section class="hero"><div class="wrap"><h1>यह पेज नहीं मिला</h1><p class="lead"><a href="/">आज का भाव देखें →</a></p></div></section>')
    open(os.path.join(OUT, "404.html"), "w", encoding="utf-8").write(nf.replace('content="index,follow,max-image-preview:large"', 'content="noindex"'))

if __name__ == "__main__":
    if os.path.exists(OUT): shutil.rmtree(OUT)
    os.makedirs(OUT)
    assets(); build_home(); build_gold(); build_silver(); build_fuel("petrol"); build_fuel("diesel"); build_lpg(); build_lpg_cities(); build_usd(); build_tools(); build_legal(); seo()
    print("pages:", len(PAGES), "date:", TODAY)
