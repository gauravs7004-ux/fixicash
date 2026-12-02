"""One footer for the whole Fixi family.

render(site, brand_html, about, cols, lang, h, note)
  site       key from SITES (this site is left out of the family strip)
  brand_html the site's own logo markup
  about      one or two lines under the logo
  cols       up to 3 columns: [(heading, [(label, href), ...]), ...]
  lang       'hi' or 'en' (labels of the family strip and legal links)
  h          turns a site path like 'about/' into a link (relative-path sites pass their own)
  note       short text for the bottom line
"""
from datetime import date
from html import escape as E

SITES = [
    ("fixikit", "Fixikit", "fixikit.com", "सारी Fixi साइटें", "All Fixi websites"),
    ("fixitype", "Fixitype", "fixitype.com", "ग्रामर, हिंदी टाइपिंग, शब्द गिनती", "Grammar, Hindi typing & word tools"),
    ("fixifile", "Fixifile", "fixifile.com", "PDF के सारे काम", "PDF tools"),
    ("fixipic", "Fixipic", "fixipic.com", "परीक्षा की फ़ोटो-सिग्नेचर", "Exam photo & signature"),
    ("fixicard", "Fixicard", "fixicard.com", "बायोडाटा, रिज़्यूमे, कार्ड", "Biodata, resume & cards"),
    ("fixibill", "Fixibill", "fixibill.com", "GST बिल, रसीद, UPI QR", "GST bills, receipts, UPI QR"),
    ("fixideck", "Fixideck", "fixideck.com", "AI से प्रेज़ेंटेशन", "AI presentations"),
    ("fixicash", "Fixicash", "fixicash.com", "आज का सोना-पेट्रोल भाव", "Daily gold & fuel rates"),
    ("fixiwealth", "Fixiwealth", "fixiwealth.com", "SIP, FD, PPF, लोन calculator", "SIP, FD, PPF & loan calculators"),
    ("fixivideo", "Fixivideo", "fixivideo.com", "वीडियो छोटा, कट, MP3, GIF", "Compress, trim & convert video"),
    ("fixiyatra", "Fixiyatra", "fixiyatra.com", "तीर्थ यात्रा गाइड और प्लानर", "Pilgrimage guides & planner"),
    ("fixicards", "Fixicards", "fixicards.com", "अपने कार्ड से ज़्यादा फ़ायदा", "Use your credit cards smarter"),
    ("fixitravel", "Fixitravel", "fixitravel.com", "विदेश यात्रा: वीज़ा, बजट, फ़ॉरेक्स", "Visa, budget & forex for trips abroad"),
    ("filedost", "FileDost", "filedost.com", "सरकारी काम की गाइड", "Sarkari paperwork guide"),
]

LEGAL = {
    "hi": [("about/", "हमारे बारे में"), ("contact/", "संपर्क"), ("privacy-policy/", "प्राइवेसी पॉलिसी"), ("terms/", "नियम और शर्तें"),
           ("pricing/", "प्राइसिंग"), ("refund-policy/", "रिफ़ंड पॉलिसी"), ("shipping-policy/", "डिलीवरी पॉलिसी")],
    "en": [("about/", "About"), ("contact/", "Contact"), ("privacy-policy/", "Privacy policy"), ("terms/", "Terms"),
           ("pricing/", "Pricing"), ("refund-policy/", "Refunds & cancellation"), ("shipping-policy/", "Delivery policy")],
}
TXT = {"hi": ("Fixi परिवार", "भारत में बना", "Fixikit का हिस्सा"), "en": ("The Fixi family", "Made in India", "A Fixikit product")}

CSS = """<style>
.fxf{background:#0E0F10!important;color:#A3A6A8;font-size:15px;line-height:1.55;margin:0!important;padding:0!important;border:0!important;text-align:left}
.fxf *{box-sizing:border-box}
.fxf a{color:#C9CBCD;text-decoration:none;margin:0;background:none}
.fxf a:hover{color:#fff;text-decoration:underline}
.fxf .fxf-w{max-width:1180px;margin:0 auto;padding:56px 24px 28px}
.fxf .fxf-top{display:grid;grid-template-columns:minmax(0,1.4fr) repeat(var(--n),minmax(0,1fr));gap:32px 40px}
.fxf h4{color:#fff;font-size:14px;font-weight:700;letter-spacing:.02em;margin:0 0 12px;padding:0}
.fxf .fxf-col a{display:block;padding:5px 0}
.fxf .fxf-brand p{margin:14px 0 0;max-width:40ch}
.fxf .fxf-pill{display:inline-block;margin-top:16px;font-size:12.5px;color:#C9CBCD;border:1px solid #2E3134;border-radius:999px;padding:5px 12px}
.fxf .fxf-fam{margin-top:40px;padding-top:28px;border-top:1px solid #26292C}
.fxf .fxf-famg{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}
.fxf .fxf-famg a{display:block;border:1px solid #26292C;border-radius:12px;padding:11px 14px}
.fxf .fxf-famg a:hover{border-color:#4A4E52;text-decoration:none}
.fxf .fxf-famg b{display:block;color:#fff;font-weight:700}
.fxf .fxf-famg span{display:block;font-size:13px;color:#8F9295;margin-top:2px}
.fxf .fxf-bot{margin-top:28px;padding-top:20px;border-top:1px solid #26292C;display:flex;flex-wrap:wrap;gap:12px 24px;justify-content:space-between;font-size:13.5px}
.fxf .fxf-legal{display:flex;flex-wrap:wrap;gap:6px 18px}
@media(max-width:900px){.fxf .fxf-top{grid-template-columns:repeat(2,minmax(0,1fr))}.fxf .fxf-brand{grid-column:1/-1}.fxf .fxf-famg{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:520px){.fxf .fxf-w{padding:44px 20px 24px}.fxf .fxf-top{gap:28px 20px}.fxf .fxf-col a{padding:6px 0}}
</style>"""


def render(site, brand_html, about, cols, lang="hi", h=lambda p: "/" + p, note=""):
    fam_h, made, part = TXT[lang]
    cols = cols[:3]
    colh = "".join(f'<div class="fxf-col"><h4>{E(t)}</h4>' + "".join(f'<a href="{u}">{E(l)}</a>' for l, u in links) + "</div>" for t, links in cols)
    fam = "".join(f'<a href="https://{d}/" rel="noopener"><b>{n}</b><span>{E(hi if lang == "hi" else en)}</span></a>'
                  for k, n, d, hi, en in SITES if k != site)
    legal = "".join(f'<a href="{h(p)}">{E(l)}</a>' for p, l in LEGAL[lang])
    me = next(n for k, n, *_ in SITES if k == site)
    bottom = f"© {date.today().year} {me} · {made}" + (f" · {E(note)}" if note else "")
    return (CSS + f'<footer class="fxf"><div class="fxf-w"><div class="fxf-top" style="--n:{len(cols)}">'
            f'<div class="fxf-brand">{brand_html}<p>{E(about)}</p><a class="fxf-pill" href="https://fixikit.com/">{part}</a></div>{colh}</div>'
            f'<div class="fxf-fam"><h4>{fam_h}</h4><div class="fxf-famg">{fam}</div></div>'
            f'<div class="fxf-bot"><nav class="fxf-legal" aria-label="{"नीतियाँ" if lang == "hi" else "Policies"}">{legal}</nav><span>{bottom}</span></div>'
            "</div></footer>")
