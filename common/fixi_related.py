# Fixi family: har tool page ke neeche doosri Fixi sites ke 3 kaam ke tools (footer se pehle).
# Chalana: python3 fixi_related.py <site> <folder>     (dobara chalane par kuch dobara nahi judta)
import os, re, sys

T = {  # key: (url, title, site, short line)
 "photo":    ("https://fixipic.com/photo-signature-resize/", "Photo & signature resize", "Fixipic", "Exact KB and size for any exam form"),
 "bgchange": ("https://fixipic.com/photo-background-change/", "White background photo", "Fixipic", "Passport and form photos in one tap"),
 "passport": ("https://fixipic.com/passport-size-photo-sheet/", "Passport photo sheet", "Fixipic", "Print-ready sheet of 6 or 8 photos"),
 "jpg2pdf":  ("https://fixifile.com/jpg-to-pdf/", "JPG to PDF", "Fixifile", "Turn photos into one PDF"),
 "pdf100":   ("https://fixifile.com/compress-pdf-to-100kb/", "Compress PDF to 100 KB", "Fixifile", "For upload limits on forms"),
 "merge":    ("https://fixifile.com/merge-pdf/", "Merge PDF", "Fixifile", "Join PDFs on your phone"),
 "word2pdf": ("https://fixifile.com/word-to-pdf/", "Word to PDF", "Fixifile", "Convert in your browser"),
 "pdf2word": ("https://fixifile.com/pdf-to-word/", "PDF to Word", "Fixifile", "Edit a PDF as a document"),
 "sarkari":  ("https://filedost.com/pariksha/", "Exam guides in Hindi", "FileDost", "Eligibility, fees and documents"),
 "kagaz":    ("https://filedost.com/kagaz/", "Document checklists", "FileDost", "Passport, PAN, Aadhaar and more"),
 "grammar":  ("https://fixitype.com/grammar-checker/", "Grammar checker", "Fixitype", "Fix English mistakes free"),
 "hindi":    ("https://fixitype.com/hindi-typing/", "Hindi typing", "Fixitype", "Type in English, get Hindi"),
 "words":    ("https://fixitype.com/word-counter/", "Word counter", "Fixitype", "Words, characters and reading time"),
 "emi":      ("https://fixiwealth.com/emi-calculator/", "EMI calculator", "Fixiwealth", "Loan EMI with full table"),
 "sip":      ("https://fixiwealth.com/sip-calculator/", "SIP calculator", "Fixiwealth", "See what your SIP can grow to"),
 "salary":   ("https://fixiwealth.com/salary-calculator/", "In-hand salary", "Fixiwealth", "CTC to monthly take-home"),
 "gstcalc":  ("https://fixiwealth.com/gst-calculator/", "GST calculator", "Fixiwealth", "Add or remove GST in seconds"),
 "gold":     ("https://fixicash.com/gold-rate-today/", "Gold rate today", "Fixicash", "Updated every day"),
 "dollar":   ("https://fixicash.com/dollar-rate-today/", "Dollar to rupee", "Fixicash", "Today's rate"),
 "fuel":     ("https://fixicash.com/trip-fuel-cost-calculator/", "Trip fuel cost", "Fixicash", "Petrol or diesel cost of a trip"),
 "discount": ("https://fixicash.com/discount-calculator/", "Discount calculator", "Fixicash", "Final price after discount"),
 "whichcard":("https://fixicards.com/which-card-to-use/", "Which credit card to use", "Fixicards", "Best card for each spend"),
 "lounge":   ("https://fixicards.com/lounge-access/", "Airport lounge access", "Fixicards", "Which of your cards gets you in"),
 "invoice":  ("https://fixibill.com/gst-invoice-generator/", "GST invoice maker", "Fixibill", "Bill with your logo, free"),
 "upiqr":    ("https://fixibill.com/upi-qr-code-generator/", "UPI QR code", "Fixibill", "Print a QR for your shop"),
 "biodata":  ("https://fixicard.com/marriage-biodata-maker/", "Marriage biodata", "Fixicard", "Hindi, Gujarati or English"),
 "resume":   ("https://fixicard.com/resume-maker/", "Resume maker", "Fixicard", "Clean resume in 2 minutes"),
 "ppt":      ("https://fixideck.com/ai-ppt-maker/", "AI PPT maker", "Fixideck", "Slides from a topic in a minute"),
 "pdf2ppt":  ("https://fixideck.com/pdf-to-ppt/", "PDF to PPT", "Fixideck", "Turn a PDF into slides"),
 "vcompress":("https://fixivideo.com/video-compressor/", "Video compressor", "Fixivideo", "Small enough for WhatsApp"),
 "reels":    ("https://fixivideo.com/resize-video-for-reels/", "Video for Reels", "Fixivideo", "9:16 without cropping faces"),
 "forex":    ("https://fixitravel.com/tools/forex-markup-calculator/", "Forex markup", "Fixitravel", "What your card really charges abroad"),
 "visa":     ("https://fixitravel.com/visa-free-countries-for-indians/", "Visa-free countries", "Fixitravel", "Where Indians can go without a visa"),
 "tripbudget":("https://fixitravel.com/tools/trip-budget-calculator/", "Trip budget", "Fixitravel", "Plan the cost of a trip abroad"),
 "yatra":    ("https://fixiyatra.com/tools/yatra-budget-calculator/", "Yatra budget", "Fixiyatra", "Cost of a pilgrimage, step by step"),
}
# (page path pattern, choices in order) — pehla pattern jo mile; usi site ke links hata kar pehle 3
RULES = [
 (r"photo|signature|passport|exam/|image|background|crop|scan", ["photo", "bgchange", "jpg2pdf", "pdf100", "sarkari", "kagaz"]),
 (r"resume|biodata", ["bgchange", "jpg2pdf", "grammar", "hindi", "photo"]),
 (r"invitation|greeting|shraddhanjali", ["hindi", "jpg2pdf", "bgchange", "upiqr"]),
 (r"pariksha|kagaz|patra|age-calculator", ["photo", "pdf100", "hindi", "jpg2pdf"]),
 (r"grammar|paraphras|hindi|typing|kruti|word-counter|case|text|readab", ["word2pdf", "resume", "ppt", "biodata"]),
 (r"pdf|word|excel|page", ["photo", "pdf2ppt", "grammar", "invoice", "merge"]),
 (r"ppt|deck", ["grammar", "pdf2word", "reels", "words"]),
 (r"invoice|quotation|bill|receipt|upi", ["gstcalc", "merge", "discount", "whichcard"]),
 (r"gst", ["invoice", "upiqr", "discount"]),
 (r"gold|silver|petrol|diesel|lpg|dollar|fuel|budget|discount|split|unit-price|emi-vs-cash", ["emi", "sip", "whichcard", "forex"]),
 (r"card|points|lounge|fee-waiver|billing|transfer|changes|alerts|wallet", ["emi", "forex", "dollar", "salary"]),
 (r"emi|loan|salary|tax|sip|fd|rd|ppf|nps|epf|swp|lumpsum|retire|inflation|cagr|hra|gratuity|interest|goal|scss|sukanya|lpa|in-hand", ["gold", "whichcard", "invoice", "salary"]),
 (r"visa|forex|currency|tcs|passport-fees|trip", ["lounge", "dollar", "passport", "yatra"]),
 (r"yatra|jyotirlinga|trek|packing", ["fuel", "tripbudget", "passport", "lounge"]),
 (r"video|gif|mp3|mp4|reels|mute|trim|rotate|speed|merge-videos|music|frame|recorder", ["ppt", "bgchange", "pdf100", "words"]),
]
DEFAULT = {"fixifile": ["photo", "pdf2ppt", "sarkari", "invoice"], "fixipic": ["jpg2pdf", "pdf100", "sarkari", "biodata"],
           "fixitype": ["word2pdf", "ppt", "resume", "words"], "fixiwealth": ["gold", "whichcard", "invoice"],
           "fixicash": ["emi", "sip", "whichcard"], "fixivideo": ["ppt", "bgchange", "pdf100"],
           "fixicards": ["emi", "forex", "dollar"], "fixibill": ["gstcalc", "merge", "upiqr"],
           "fixicard": ["bgchange", "jpg2pdf", "hindi"], "fixideck": ["grammar", "pdf2word", "reels"],
           "fixitravel": ["lounge", "dollar", "passport"], "fixiyatra": ["fuel", "tripbudget", "passport"],
           "filedost": ["photo", "pdf100", "hindi"]}
SKIP = re.compile(r"^(about|contact|pricing|privacy-policy|terms|refund-policy|shipping-policy|pro|app|account|admin|404)(/|\.html|$)")
CSS = ("<style>.fxrel{margin:40px auto 0;max-width:1100px;padding:0 20px;font-family:inherit}.fxrel h2{font-size:18px;font-weight:600;margin:0 0 12px;color:#2a2b2d}"
       ".fxrel-g{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px}.fxrel-g a{display:block;text-decoration:none;color:#2a2b2d;background:#fff;"
       "border:1px solid #e7e6e2;border-radius:12px;padding:12px 14px}.fxrel-g a:hover{border-color:#0f766e}.fxrel-g b{display:block;font-size:15px;font-weight:600}"
       ".fxrel-g span{display:block;font-size:13px;color:#6b6c69;margin-top:2px}.fxrel-g i{font-style:normal;color:#0f766e;font-weight:600}"
       ".fxrel p{font-size:13.5px;margin:10px 0 0;color:#6b6c69}.fxrel p a{color:#0f766e;font-weight:600;text-decoration:none}</style>")


def pick(site, rel):
    host = site + ".com"
    for pat, keys in RULES:
        if re.search(pat, rel):
            out = [k for k in keys if host not in T[k][0]]
            if len(out) >= 3:
                return out[:3]
    return [k for k in DEFAULT[site] if host not in T[k][0]][:3]


def block(keys):
    cards = "".join(f'<a href="{T[k][0]}"><b>{T[k][1]}</b><span><i>{T[k][2]}</i> · {T[k][3]}</span></a>' for k in keys)
    return (f'<section class="fxrel" id="fxrel">{CSS}<h2>More free tools from the Fixi family</h2><div class="fxrel-g">{cards}</div>'
            f'<p>See all 200+ tools at <a href="https://fixikit.com/">fixikit.com</a></p></section>')


def run(site, root):
    n = 0
    for d, _, files in os.walk(root):
        if "/.git" in d or "node_modules" in d:
            continue
        for f in files:
            if not f.endswith(".html"):
                continue
            p = os.path.join(d, f)
            rel = os.path.relpath(p, root).replace(os.sep, "/")
            if SKIP.match(rel) or rel.startswith("google"):
                continue
            h = open(p, encoding="utf8").read()
            if 'id="fxrel"' in h or 'class="fx-rel"' in h:   # pehle se Fixi family block hai
                continue
            if "<footer" not in h or re.search(r'<meta name="robots" content="[^"]*noindex', h):
                continue
            path = "" if rel == "index.html" else rel.rsplit("/index.html", 1)[0]
            h = h.replace("<footer", block(pick(site, path or site)) + "<footer", 1)
            open(p, "w", encoding="utf8").write(h)
            n += 1
    return n


if __name__ == "__main__":
    print(sys.argv[1], "related blocks:", run(sys.argv[1], sys.argv[2]))
