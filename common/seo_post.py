"""Fixi SEO pass. Run on a built site after build and before comfort.py.

  python3 seo_post.py <site> <dist-dir>

Per content page: puts the target keyword (from kwmap.py) into the title and meta
description where missing, adds meta keywords, keeps og/twitter titles in sync,
fills missing Open Graph tags, and adds a small "related Fixi tools" block with
contextual links to sister sites. Per site: Google site-verification file and the
IndexNow key file.
"""
import html, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kwmap

MARK = "<!--fixi-seo-->"
INDEXNOW_KEY = "f1x1a7c3d9e24b6f8a0c5e7d2b4a6c8e1"
GSC_FILE = "google5a5eee99af298820.html"
GSC_BODY = "google-site-verification: google5a5eee99af298820.html"

BRAND = {"fixikit": "Fixikit", "fixifile": "Fixifile", "filedost": "FileDost", "fixipic": "Fixipic", "fixibill": "Fixibill", "fixicard": "Fixicard",
         "fixideck": "Fixideck", "fixitype": "Fixitype", "fixicash": "Fixicash", "fixiwealth": "Fixiwealth", "fixivideo": "Fixivideo",
         "fixiyatra": "Fixiyatra", "fixitravel": "Fixitravel", "fixicards": "Fixicards"}
HINDI = {"filedost", "fixipic", "fixicash", "fixiyatra", "fixicard"}

# (url, english label, hindi label) — contextual sister-site links, chosen per page topic
L = {
 "w_tax": ("https://fixiwealth.com/income-tax-calculator/", "Income tax calculator 2026-27", "इनकम टैक्स कैलकुलेटर 2026-27"),
 "w_sip": ("https://fixiwealth.com/sip-calculator/", "SIP calculator", "SIP कैलकुलेटर"),
 "w_emi": ("https://fixiwealth.com/emi-calculator/", "EMI calculator", "EMI कैलकुलेटर"),
 "w_hra": ("https://fixiwealth.com/hra-exemption-calculator/", "HRA exemption calculator", "HRA छूट कैलकुलेटर"),
 "w_gst": ("https://fixiwealth.com/gst-calculator/", "GST calculator", "GST कैलकुलेटर"),
 "w_inf": ("https://fixiwealth.com/inflation-calculator/", "Inflation calculator", "महँगाई कैलकुलेटर"),
 "b_gst": ("https://fixibill.com/gst-invoice-generator/", "Free GST invoice generator", "मुफ़्त GST बिल बनाएँ"),
 "b_rent": ("https://fixibill.com/rent-receipt-generator/", "Rent receipt for HRA", "HRA के लिए किराया रसीद"),
 "b_upi": ("https://fixibill.com/upi-qr-code-generator/", "UPI QR code generator", "UPI QR कोड बनाएँ"),
 "c_bio": ("https://fixicard.com/marriage-biodata-maker/", "Marriage biodata maker", "शादी का बायोडाटा बनाएँ"),
 "c_cv": ("https://fixicard.com/resume-maker/", "Resume maker", "रिज़्यूमे बनाएँ"),
 "cs_gold": ("https://fixicash.com/gold-rate-today/", "Gold rate today", "आज का सोने का भाव"),
 "cs_fuel": ("https://fixicash.com/petrol-price-today/", "Petrol price today", "आज का पेट्रोल भाव"),
 "cs_usd": ("https://fixicash.com/dollar-rate-today/", "Dollar rate today", "आज का डॉलर भाव"),
 "cs_trip": ("https://fixicash.com/trip-fuel-cost-calculator/", "Road trip fuel cost", "सफ़र का पेट्रोल ख़र्च"),
 "cs_emi": ("https://fixicash.com/emi-vs-cash/", "No-cost EMI vs cash", "No-cost EMI या कैश?"),
 "cd_which": ("https://fixicards.com/which-card-to-use/", "Which credit card to use", "कौन सा क्रेडिट कार्ड इस्तेमाल करें"),
 "cd_pts": ("https://fixicards.com/points-value/", "Credit card points value", "क्रेडिट कार्ड पॉइंट्स की क़ीमत"),
 "cd_lounge": ("https://fixicards.com/lounge-access/", "Airport lounge access cards", "एयरपोर्ट लाउंज वाले कार्ड"),
 "t_visa": ("https://fixitravel.com/visa-free-countries-for-indians/", "Visa-free countries for Indians", "भारतीयों के लिए वीज़ा-फ़्री देश"),
 "t_fx": ("https://fixitravel.com/tools/forex-markup-calculator/", "Forex markup calculator", "फ़ॉरेक्स मार्कअप कैलकुलेटर"),
 "t_pp": ("https://fixitravel.com/guides/passport-fees-india/", "Passport fees 2026", "पासपोर्ट फ़ीस 2026"),
 "y_dham": ("https://fixiyatra.com/yatra/char-dham-yatra/", "Char Dham Yatra guide", "चार धाम यात्रा गाइड"),
 "y_bud": ("https://fixiyatra.com/tools/yatra-budget-calculator/", "Yatra budget calculator", "यात्रा बजट कैलकुलेटर"),
 "p_photo": ("https://fixipic.com/photo-signature-resize/", "Exam photo & signature resize", "फ़ोटो-सिग्नेचर KB में"),
 "p_pass": ("https://fixipic.com/passport-size-photo-sheet/", "Passport size photo sheet", "पासपोर्ट साइज़ फ़ोटो शीट"),
 "f_pdf": ("https://fixifile.com/compress-pdf/", "Compress PDF to any size", "PDF का साइज़ कम करें"),
 "f_jpg": ("https://fixifile.com/jpg-to-pdf/", "JPG to PDF", "फ़ोटो से PDF बनाएँ"),
 "f_merge": ("https://fixifile.com/merge-pdf/", "Merge PDF", "PDF जोड़ें"),
 "d_exam": ("https://filedost.com/pariksha/", "Exam eligibility & fees (Hindi)", "परीक्षा योग्यता और फ़ीस"),
 "d_docs": ("https://filedost.com/kagaz/", "Sarkari documents checklist", "सरकारी दस्तावेज़ों की लिस्ट"),
 "d_letter": ("https://filedost.com/patra/", "Application formats in Hindi", "हिंदी में आवेदन पत्र"),
 "ty_hi": ("https://fixitype.com/hindi-typing/", "English to Hindi typing", "हिंदी टाइपिंग"),
 "ty_gram": ("https://fixitype.com/grammar-checker/", "Free grammar checker", "ग्रामर चेकर"),
 "ty_wc": ("https://fixitype.com/word-counter/", "Word counter", "शब्द गिनें"),
 "dk_ppt": ("https://fixideck.com/ai-ppt-maker/", "AI PPT maker", "AI से PPT बनाएँ"),
 "dk_hi": ("https://fixideck.com/hindi-ppt-maker/", "Hindi PPT maker", "हिंदी PPT बनाएँ"),
 "v_comp": ("https://fixivideo.com/video-compressor/", "Compress video for WhatsApp", "वीडियो का साइज़ कम करें"),
 "v_reels": ("https://fixivideo.com/resize-video-for-reels/", "Resize video for Reels", "Reels के लिए वीडियो"),
}
# site -> [(path regex, [link keys])], first match wins; "" matches everything
REL = {
 "fixiwealth": [(r"income-tax|lpa|salary|in-hand|hra", ["b_rent", "cd_which", "b_gst"]), (r"emi|loan", ["cs_emi", "cd_which", "cs_gold"]), (r"gst", ["b_gst", "b_upi", "cs_gold"]),
                (r"", ["cs_gold", "cd_pts", "t_fx"])],
 "fixicash": [(r"gold|silver|jewel", ["w_sip", "w_inf", "cd_pts"]), (r"petrol|diesel|fuel|trip", ["y_bud", "cd_which", "w_emi"]), (r"dollar", ["t_fx", "t_visa", "cd_lounge"]),
              (r"emi", ["w_emi", "cd_which", "b_gst"]), (r"", ["w_sip", "w_tax", "b_gst"])],
 "fixicards": [(r"lounge", ["t_visa", "t_fx", "cs_usd"]), (r"", ["t_fx", "w_emi", "cs_emi"])],
 "fixitravel": [(r"tcs|forex|currency|budget", ["cd_lounge", "cd_which", "cs_usd"]), (r"passport", ["p_pass", "d_docs", "t_visa"]), (r"", ["p_pass", "t_fx", "cd_lounge"])],
 "fixiyatra": [(r"", ["cs_trip", "cs_fuel", "t_visa"])],
 "fixipic": [(r"exam", ["d_exam", "f_pdf", "ty_hi"]), (r"passport", ["t_pp", "d_docs", "f_jpg"]), (r"", ["d_exam", "f_pdf", "f_jpg"])],
 "filedost": [(r"pariksha|age", ["p_photo", "f_pdf", "ty_hi"]), (r"kagaz", ["p_pass", "f_jpg", "f_pdf"]), (r"patra", ["ty_hi", "f_jpg", "c_cv"]), (r"", ["p_photo", "f_pdf", "ty_hi"])],
 "fixifile": [(r"photo|image|signature", ["p_photo", "d_exam", "p_pass"]), (r"", ["p_photo", "ty_wc", "b_gst"])],
 "fixitype": [(r"hindi|kruti", ["c_bio", "d_letter", "dk_hi"]), (r"grammar|paraphras|word|readab|text|case", ["dk_ppt", "f_pdf", "c_cv"]), (r"", ["w_sip", "f_pdf", "dk_ppt"])],
 "fixideck": [(r"hindi", ["ty_hi", "f_pdf", "p_photo"]), (r"", ["ty_gram", "f_pdf", "v_reels"])],
 "fixivideo": [(r"", ["p_photo", "dk_ppt", "f_pdf"])],
 "fixibill": [(r"rent", ["w_hra", "w_tax", "b_upi"]), (r"", ["w_gst", "c_bio", "cs_emi"])],
 "fixicard": [(r"biodata", ["ty_hi", "p_pass", "f_pdf"]), (r"resume", ["ty_gram", "p_pass", "f_pdf"]), (r"", ["ty_hi", "b_upi", "p_photo"])],
 "fixikit": [],
}

g = lambda rx, t: (lambda m: m.group(1) if m else None)(re.search(rx, t, re.S | re.I))
dev = lambda s: len(re.findall(r"[ऀ-ॿ]", s)) > len(re.findall(r"[A-Za-z]", s))


def norm(s):
    s = re.sub(r"[^a-z0-9ऀ-ॿ]+", " ", html.unescape(s).lower())
    return re.sub(r"(\d)\s+(kb|mb|lpa|lakh|crore)", r"\1\2", s).strip()


STOP = {"in", "for", "to", "the", "of", "a", "and", "online", "free", "today", "kaise", "ke", "liye"}


def has(kw, text):
    t = norm(text).split(); tj = " ".join(t)
    return all(w in t or w in tj for w in norm(kw).split() if w not in STOP)


SMALL = {"to", "for", "in", "of", "the", "and", "with", "on", "vs", "se", "ka", "ki", "ke", "me", "mein"}
ACR = {"emi", "sip", "ppf", "fd", "rd", "gst", "hra", "nps", "epf", "cagr", "lpg", "upi", "pdf", "ppt", "ai", "ssc", "tcs", "usd", "inr", "lpa", "cv", "qr", "uae", "uk", "usa", "kb", "mp3", "mp4", "gif"}


def nice(kw):
    out = []
    for i, w in enumerate(kw.split()):
        lw = w.lower()
        if not w.isascii() or w.isupper() and len(w) > 1: out.append(w)
        elif lw in ACR: out.append(lw.upper())
        elif re.match(r"^\d+kb$", lw): out.append(lw[:-2] + " KB")
        elif i and lw in SMALL: out.append(lw)
        else: out.append(w[:1].upper() + w[1:])
    return " ".join(out)


def cut(s, n):
    if len(s) <= n: return s
    s = s[:n].rsplit(" ", 1)[0].rstrip(",;:–-—|")
    return s + "…"


def fix_title(site, title, kw):
    t = html.unescape(title); b = BRAND[site]
    if site == "fixicards" and "Where to Use It, Caps, Points Value & Fee Waiver" in t:
        t = t.replace("Where to Use It, Caps, Points Value & Fee Waiver", "Benefits, Best Use, Points Value & Fee Waiver")
    orig = t
    if not has(kw, t):
        core, sep, tail = (t.rpartition(" | ") if " | " in t else (t, "", ""))
        if dev(core):  # Hindi title: add the Roman-script search phrase people type
            m = re.search(r"[:—–]", core)
            core = (core[:m.start()].rstrip() + f" ({nice(kw)})" + (" " if core[m.start()] in "—–" else "") + core[m.start():]) if m else f"{core} ({nice(kw)})"
        else:
            core = f"{nice(kw)}: {core}"
        t = core + (sep + tail if sep else "")
        if len(t) > 75 and len(orig) <= 75: t = orig  # don't push a title past what Google shows
    if len(t) > 72 and t.endswith(" | " + b):
        t = t[: -len(" | " + b)]
    return t


def fix_desc(site, d, kw):
    d = html.unescape(d or "")
    if has(kw, d) or not kw: return d
    lead = nice(kw)
    return cut(f"{lead} — {d}", 165)


def related(site, path):
    for rx, keys in REL.get(site, []):
        if re.search(rx, path):
            hi = site in HINDI
            items = "".join(f'<a href="{L[k][0]}" style="display:block;padding:12px 14px;border-radius:12px;border:1px solid rgba(127,127,127,.22);background:rgba(127,127,127,.06);text-decoration:none;color:inherit;font-weight:600">{html.escape(L[k][2] if hi else L[k][1])} →</a>' for k in keys)
            head = "Fixi परिवार के और मुफ़्त टूल" if hi else "More free tools from the Fixi family"
            return (f'<aside class="fx-rel" aria-label="{head}" style="max-width:1100px;margin:40px auto 8px;padding:0 20px;box-sizing:border-box">'
                    f'<h2 style="font-size:19px;margin:0 0 12px;line-height:1.3">{head}</h2><div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:10px">{items}</div></aside>')
    return ""


def set_meta(t, name, val, prop=False):
    a = "property" if prop else "name"; val = html.escape(val, quote=True)
    rx = rf'<meta {a}="{re.escape(name)}" content="[^"]*"\s*/?>'
    tag = f'<meta {a}="{name}" content="{val}">'
    return re.sub(rx, tag, t, count=1) if re.search(rx, t) else t.replace("</head>", tag + "</head>", 1)


def process(site, root):
    n = 0
    for dp, dn, fn in os.walk(root):
        dn[:] = [x for x in dn if x not in ("assets", "netlify", "node_modules", "og", "fonts")]
        if "index.html" not in fn: continue
        p = os.path.join(dp, "index.html"); rel = os.path.relpath(dp, root); rel = "" if rel == "." else rel
        t = open(p, encoding="utf-8").read()
        if MARK in t or "<head" not in t: continue
        robots = g(r'<meta name="robots" content="([^"]*)"', t) or ""
        title = g(r"<title>(.*?)</title>", t) or BRAND[site]
        desc = g(r'<meta name="description" content="([^"]*)"', t)
        content = rel.split("/")[0] not in kwmap.SKIP and "noindex" not in robots
        if content:
            kw, sec = kwmap.keywords(site, rel)
            nt = fix_title(site, title, kw) if rel else html.unescape(title); nd = fix_desc(site, desc, kw)
            t = re.sub(r"<title>.*?</title>", "<title>" + html.escape(nt, quote=False) + "</title>", t, count=1, flags=re.S)
            if nd: t = set_meta(t, "description", nd)
            kws = [kw] + [s for s in sec if s.lower() != kw.lower()][:6]
            t = set_meta(t, "keywords", ", ".join(dict.fromkeys(kws)))
            title, desc = nt, nd
            blk = related(site, rel)
            if blk and "<footer" in t and "fx-rel" not in t:
                i = t.find("<footer"); t = t[:i] + blk + t[i:]
        # Open Graph / Twitter: fill gaps, keep titles in sync
        canon = g(r'<link rel="canonical" href="([^"]*)"', t) or f"https://{site}.com/" + (rel + "/" if rel else "")
        t = set_meta(t, "og:title", html.unescape(title), prop=True)
        if desc: t = set_meta(t, "og:description", html.unescape(desc), prop=True)
        if 'property="og:url"' not in t: t = set_meta(t, "og:url", canon, prop=True)
        if 'property="og:type"' not in t: t = set_meta(t, "og:type", "website", prop=True)
        if 'property="og:site_name"' not in t: t = set_meta(t, "og:site_name", BRAND[site], prop=True)
        if 'property="og:image"' not in t:
            img = next((f"https://{site}.com/{c}" for c in ("og.png", "og-home.png", "og/home.png", "og.jpg") if os.path.exists(os.path.join(root, c))), None)
            if img: t = set_meta(t, "og:image", img, prop=True)
        if 'name="twitter:card"' not in t: t = set_meta(t, "twitter:card", "summary_large_image")
        t = set_meta(t, "twitter:title", html.unescape(title))
        t = t.replace("</head>", MARK + "</head>", 1)
        open(p, "w", encoding="utf-8").write(t); n += 1
    open(os.path.join(root, INDEXNOW_KEY + ".txt"), "w").write(INDEXNOW_KEY)
    if not os.path.exists(os.path.join(root, GSC_FILE)): open(os.path.join(root, GSC_FILE), "w").write(GSC_BODY)
    return n


if __name__ == "__main__":
    site, root = sys.argv[1], sys.argv[2]
    print(site, process(site, root), "pages tuned")
