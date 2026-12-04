"""Fixi keyword map: target keywords for every content page of every Fixi site.

keywords(site, path) -> (primary, [secondary...])
Built from competitor research (Dec 2026): Groww/ClearTax/Bankbazaar (calculators),
Goodreturns/AajTak (rates), iLovePDF/Smallpdf (PDF), Testbook/onlineresult (exam photos),
indiatyping/Quillbot (typing, grammar), Bajaj/Bankbazaar/Wego (visa), cardtrail/cardadvisor
(cards), registration guides (yatra), Movavi/Clideo (video), MagicSlides/Gamma (PPT),
biodata/invoice makers. Phrases follow how Indians actually type queries: English,
Hinglish and Hindi.
"""
import re

T = lambda s: s.replace("-", " ")
CITY_HI = {"delhi": "दिल्ली", "mumbai": "मुंबई", "kolkata": "कोलकाता", "chennai": "चेन्नई", "bengaluru": "बेंगलुरु", "hyderabad": "हैदराबाद"}

SITE = {
 "fixikit": ("free online tools india", ["free tools for india", "pdf tools", "exam photo resize", "biodata maker", "gst invoice maker", "sip calculator", "fixi tools"]),
 "fixifile": ("free pdf tools online", ["compress pdf", "merge pdf", "pdf to word", "jpg to pdf", "ilovepdf alternative", "pdf tools without upload"]),
 "filedost": ("sarkari kaam guide hindi", ["सरकारी दस्तावेज़ कैसे बनवाएँ", "certificate kaise banaye", "exam eligibility hindi", "application format in hindi", "sarkari form help"]),
 "fixipic": ("exam photo and signature resize", ["photo resize in kb", "signature resize 20kb", "passport size photo maker", "ssc photo size", "photo ko 20kb kaise kare"]),
 "fixibill": ("free gst invoice generator", ["bill maker online free", "gst bill format", "quotation maker", "rent receipt generator", "upi qr code generator"]),
 "fixicard": ("marriage biodata maker", ["biodata for marriage in hindi", "resume maker free", "invitation card maker", "shraddhanjali card maker", "शादी बायोडाटा"]),
 "fixideck": ("ai ppt maker", ["ai presentation maker free", "ppt maker in hindi", "ppt banane wala app", "editable powerpoint ai", "school project ppt"]),
 "fixitype": ("free grammar checker", ["english to hindi typing", "paraphrasing tool free", "word counter", "kruti dev to unicode", "grammarly alternative free"]),
 "fixicash": ("aaj ka sone ka bhav", ["gold rate today", "petrol price today", "diesel price today", "lpg cylinder price today", "dollar rate today", "सोने का भाव"]),
 "fixiwealth": ("sip calculator", ["emi calculator", "income tax calculator 2026-27", "in hand salary calculator", "ppf calculator", "fd calculator", "financial calculators india"]),
 "fixivideo": ("compress video online", ["reduce video size", "video compressor for whatsapp", "video to mp3", "trim video online", "video tools without upload"]),
 "fixiyatra": ("तीर्थ यात्रा गाइड", ["char dham yatra 2026", "kedarnath yatra", "vaishno devi yatra", "12 jyotirlinga", "yatra kharcha", "pilgrimage guide hindi"]),
 "fixitravel": ("visa free countries for indians", ["visa on arrival for indians", "trip budget calculator", "forex markup calculator", "tcs on foreign travel", "passport fees india"]),
 "fixicards": ("which credit card to use", ["credit card reward points value", "credit card fee waiver", "credit card billing cycle", "credit card lounge access", "best way to redeem credit card points"]),
}

PAGE = {  # exact overrides
 ("fixiwealth", "income-tax-calculator"): ("income tax calculator 2026-27", ["new vs old regime calculator", "income tax calculator fy 2026-27", "tax on 15 lakh salary", "income tax calculator india", "87a rebate 12 lakh"]),
 ("fixiwealth", "in-hand-salary"): ("in hand salary calculator", ["ctc to in hand salary", "take home salary calculator", "salary calculator india", "lpa to monthly salary"]),
 ("fixiwealth", "salary-calculator"): ("salary calculator", ["ctc to in hand calculator", "in hand salary calculator", "take home salary india", "monthly salary from ctc"]),
 ("fixiwealth", "emi-table"): ("emi table", ["home loan emi chart", "emi per lakh", "loan emi table 2026", "emi for 20 years"]),
 ("fixiwealth", "interest-rates"): ("ppf interest rate 2026", ["small savings interest rates", "sukanya samriddhi interest rate", "fd interest rates", "post office interest rates 2026"]),
 ("fixiwealth", "hra-exemption-calculator"): ("hra exemption calculator", ["hra calculation", "hra 50% metro cities 2026", "hra for ahmedabad bengaluru pune hyderabad", "hra exemption rule"]),
 ("fixiwealth", "sukanya-samriddhi-calculator"): ("sukanya samriddhi yojana calculator", ["ssy calculator", "sukanya yojana maturity", "sukanya samriddhi interest rate"]),
 ("fixicash", "gold-rate-today"): ("aaj ka sone ka bhav", ["gold rate today", "22 carat gold rate today", "24 carat gold price", "सोने का भाव आज", "gold price in india today"]),
 ("fixicash", "silver-rate-today"): ("aaj ka chandi ka bhav", ["silver rate today", "silver price per kg today", "चाँदी का भाव", "silver rate in india"]),
 ("fixicash", "lpg-cylinder-price"): ("lpg cylinder price today", ["gas cylinder price today", "14.2 kg lpg price", "commercial cylinder price", "गैस सिलेंडर का दाम"]),
 ("fixicash", "dollar-rate-today"): ("dollar rate today", ["usd to inr today", "dollar to rupee", "1 dollar in rupees today", "डॉलर का भाव"]),
 ("fixicash", "petrol-price-today"): ("petrol price today", ["aaj petrol ka rate", "petrol rate today india", "पेट्रोल का भाव", "petrol price in my city"]),
 ("fixicash", "diesel-price-today"): ("diesel price today", ["aaj diesel ka rate", "diesel rate today india", "डीज़ल का भाव"]),
 ("fixicash", "gold-jewellery-price-calculator"): ("gold jewellery price calculator", ["making charges calculator", "gold price with gst and making", "जेवर की कीमत कैसे निकालें"]),
 ("fixitype", "grammar-checker"): ("free grammar checker", ["grammarly alternative free", "english grammar check online", "sentence correction online", "grammar checker india"]),
 ("fixitype", "hindi-typing"): ("english to hindi typing", ["hindi typing online", "type in hindi", "हिंदी टाइपिंग", "hinglish to hindi", "google hindi input alternative"]),
 ("fixitype", "paraphrasing-tool"): ("paraphrasing tool free", ["rewrite sentence online", "quillbot alternative free", "rephrase tool", "article rewriter"]),
 ("fixitype", "kruti-dev-to-unicode"): ("kruti dev to unicode", ["kruti dev to mangal", "unicode to kruti dev", "kruti dev converter"]),
 ("fixitype", "land-area-converter"): ("land area converter", ["bigha to acre", "guntha to square feet", "bigha calculator", "hectare to bigha"]),
 ("fixitype", "cgpa-to-percentage"): ("cgpa to percentage", ["cgpa to percentage calculator", "cbse cgpa to percentage", "9.5 cgpa in percentage"]),
 ("fixideck", "ai-ppt-maker"): ("ai ppt maker", ["ai presentation maker free", "ppt maker ai", "make ppt with ai", "gamma alternative", "magicslides alternative"]),
 ("fixideck", "hindi-ppt-maker"): ("hindi ppt maker", ["ppt in hindi", "hindi presentation maker", "हिंदी में ppt कैसे बनाएँ"]),
 ("fixideck", "pdf-to-ppt"): ("pdf to ppt", ["pdf to ppt converter free", "convert pdf to powerpoint", "pdf to ppt ai"]),
 ("fixideck", "pitch-deck-maker"): ("pitch deck maker", ["startup pitch deck", "investor presentation maker", "pitch deck template india"]),
 ("fixideck", "school-project-ppt"): ("school project ppt", ["ppt for school project", "class 8 ppt topics", "school ppt maker"]),
 ("fixicard", "marriage-biodata-maker"): ("marriage biodata maker", ["biodata for marriage", "biodata format for marriage in hindi", "shadi biodata", "शादी बायोडाटा", "biodata maker free"]),
 ("fixicard", "resume-maker"): ("resume maker free", ["resume in hindi", "cv maker online free", "simple resume format", "fresher resume"]),
 ("fixicard", "invitation-card-maker"): ("invitation card maker", ["shadi card maker online free", "wedding invitation maker", "nimantran patra"]),
 ("fixicard", "greeting-card-maker"): ("greeting card maker", ["birthday card maker", "festival wishes card", "diwali greeting card"]),
 ("fixicard", "shraddhanjali-card-maker"): ("shraddhanjali card maker", ["shok sandesh card", "श्रद्धांजलि संदेश", "tribute card online", "uthavna card"]),
 ("fixibill", "gst-invoice-generator"): ("gst invoice generator", ["gst bill format", "tax invoice format india", "free invoice maker", "gst bill maker online"]),
 ("fixibill", "bill-maker"): ("bill maker online free", ["cash memo format", "kacha bill format", "simple bill format", "bill book online"]),
 ("fixibill", "quotation-maker"): ("quotation maker", ["quotation format", "quotation format in word", "price quotation online free"]),
 ("fixibill", "rent-receipt-generator"): ("rent receipt generator", ["rent receipt for hra", "rent receipt format", "house rent receipt online"]),
 ("fixibill", "upi-qr-code-generator"): ("upi qr code generator", ["upi qr code with amount", "make upi qr code free", "payment qr code for shop"]),
 ("fixiyatra", "12-jyotirlinga"): ("12 jyotirlinga", ["12 ज्योतिर्लिंग के नाम", "12 jyotirlinga list with place", "jyotirlinga yatra route", "12 jyotirlinga darshan"]),
 ("fixiyatra", "tools/yatra-budget-calculator"): ("yatra budget calculator", ["yatra kharcha", "char dham yatra cost", "tirth yatra budget", "यात्रा का खर्च"]),
 ("fixiyatra", "tools/trek-time-calculator"): ("trek time calculator", ["kedarnath trek time", "vaishno devi trek time", "चढ़ाई में कितना समय"]),
 ("fixiyatra", "tools/yatra-packing-checklist"): ("yatra packing list", ["char dham packing list", "kedarnath packing list", "यात्रा के लिए सामान"]),
 ("fixitravel", "visa-free-countries-for-indians"): ("visa free countries for indians", ["visa free countries for indians 2026", "visa on arrival countries for indians", "countries without visa for indian passport"]),
 ("fixitravel", "guides/tcs-on-foreign-travel"): ("tcs on foreign travel", ["tcs on forex card", "tcs on international credit card", "tcs on tour package 2026", "lrs tcs 10 lakh"]),
 ("fixitravel", "guides/passport-fees-india"): ("passport fees india", ["passport fees 2026", "tatkal passport fees", "passport renewal fees"]),
 ("fixitravel", "tools/forex-markup-calculator"): ("forex markup calculator", ["forex markup on credit card", "zero forex markup card", "best way to pay abroad"]),
 ("fixitravel", "tools/trip-budget-calculator"): ("trip budget calculator", ["international trip cost from india", "foreign trip budget planner"]),
 ("fixitravel", "tools/currency-converter"): ("currency converter", ["inr converter", "usd to inr", "aed to inr", "thb to inr"]),
 ("fixicards", "which-card-to-use"): ("which credit card to use", ["best card for amazon", "best card for swiggy zomato", "best card for fuel", "best credit card for upi"]),
 ("fixicards", "points-value"): ("credit card reward points value", ["hdfc reward points value", "axis edge miles value", "how to redeem credit card points", "reward point worth in rupees"]),
 ("fixicards", "fee-waiver-tracker"): ("credit card fee waiver", ["annual fee waiver spend", "credit card annual fee reversal"]),
 ("fixicards", "billing-cycle-planner"): ("credit card billing cycle", ["interest free period credit card", "best day to use credit card", "credit card due date reminder"]),
 ("fixicards", "lounge-access"): ("credit card lounge access", ["free airport lounge credit card", "lounge access cards india 2026"]),
 ("fixicards", "wallet"): ("credit card manager", ["track credit cards", "credit card points tracker", "my card wallet"]),
}

VIDEO = {"video-compressor": ("compress video online", ["reduce video size", "video compressor for whatsapp", "compress video without losing quality", "mp4 compressor"]),
 "trim-video": ("trim video online", ["cut video online", "video cutter", "trim mp4"]), "video-to-mp3": ("video to mp3", ["mp4 to mp3", "extract audio from video", "video to audio converter"]),
 "video-to-gif": ("video to gif", ["mp4 to gif", "gif maker from video"]), "mute-video": ("mute video", ["remove audio from video", "remove sound from video"]),
 "resize-video-for-reels": ("resize video for reels", ["9:16 video converter", "instagram reels size", "youtube shorts size"]),
 "rotate-video": ("rotate video", ["rotate video online", "flip video"]), "video-speed-changer": ("change video speed", ["slow motion video online", "speed up video"]),
 "convert-to-mp4": ("convert to mp4", ["mov to mp4", "webm to mp4", "mkv to mp4"]), "merge-videos": ("merge videos", ["join videos online", "combine videos"]),
 "add-music-to-video": ("add music to video", ["add audio to video", "background music to video"]), "screen-recorder": ("screen recorder online", ["record screen free", "screen recorder without app"]),
 "webcam-recorder": ("webcam recorder", ["record webcam online"]), "video-frame-grabber": ("video to image", ["extract frame from video", "video thumbnail grabber"])}

DOC_HI = {"aadhaar-update": "aadhaar update", "birth-certificate": "birth certificate", "caste-certificate": "caste certificate", "domicile-certificate": "domicile certificate",
 "driving-licence": "driving licence", "income-certificate": "income certificate", "pan-card": "pan card", "passport": "passport", "ration-card": "ration card", "voter-id": "voter id card"}
YATRA_HI = {"kedarnath-yatra": "केदारनाथ", "badrinath-yatra": "बद्रीनाथ", "char-dham-yatra": "चार धाम", "vaishno-devi-yatra": "वैष्णो देवी", "amarnath-yatra": "अमरनाथ",
 "ayodhya": "अयोध्या", "jagannath-puri": "जगन्नाथ पुरी", "kashi-vishwanath": "काशी विश्वनाथ", "mahakaleshwar-ujjain": "महाकालेश्वर उज्जैन", "mathura-vrindavan": "मथुरा वृंदावन",
 "rameswaram": "रामेश्वरम", "shirdi-sai-baba": "शिरडी साईं बाबा", "somnath-dwarka": "सोमनाथ द्वारका", "tirupati-balaji": "तिरुपति बालाजी"}
CARD_NAME = lambda slug: " ".join(w if w.isupper() else w.capitalize() for w in T(slug).split()).replace("Hdfc", "HDFC").replace("Sbi", "SBI").replace("Icici", "ICICI").replace("Idfc", "IDFC").replace("Hsbc", "HSBC").replace("Irctc", "IRCTC").replace("Bpcl", "BPCL").replace("Hpcl", "HPCL").replace("Rbl", "RBL").replace("Au ", "AU ").replace("Bob ", "BOB ").replace("Rupay", "RuPay").replace("Onecard", "OneCard").replace("Phonepe", "PhonePe")


def keywords(site, path):
    p = path.strip("/")
    if (site, p) in PAGE: return PAGE[(site, p)]
    last = p.split("/")[-1] if p else ""
    if not p: return SITE[site]
    if site == "fixiwealth":
        m = re.match(r"emi-for-([\w-]+)-loan", last)
        if m:
            a = T(m.group(1)); return (f"emi for {a} loan", [f"{a} loan emi", f"{a} home loan emi for 20 years", f"{a} loan emi calculator", f"{a} personal loan emi"])
        m = re.match(r"(\d+)-lpa-in-hand-salary", last)
        if m:
            n = m.group(1); return (f"{n} lpa in hand salary", [f"{n} lpa salary per month", f"{n} lakh ctc in hand", f"{n} lpa in hand salary new tax regime", f"{n} lpa means"])
        k = T(last); return (k, [f"{k} online", f"{k} india", f"{k} 2026", f"free {k}"])
    if site == "fixicash":
        if "/" in p:
            fuel, city = p.split("/", 1); c = T(city).title()
            if fuel.startswith("lpg"):
                return (f"lpg cylinder price in {c.lower()} today", [f"{c} gas cylinder rate", f"{CITY_HI.get(city, c)} में गैस सिलेंडर का भाव", f"14.2 kg lpg price {c.lower()}"])
            if not fuel.startswith(("petrol", "diesel")):
                k = T(fuel); return (f"{k} {c.lower()}", [f"{k} in {c.lower()}"])
            f = "petrol" if fuel.startswith("petrol") else "diesel"
            return (f"{f} price in {c.lower()} today", [f"{c} {f} rate", f"aaj {c.lower()} mein {f} ka rate", f"{CITY_HI.get(city, c)} में {'पेट्रोल' if f == 'petrol' else 'डीज़ल'} का भाव", f"{f} price {c.lower()}"])
        k = T(last); return (k, [f"{k} online", f"{k} hindi", f"free {k}"])
    if site == "fixicards":
        if p.startswith("cards/"):
            n = CARD_NAME(last); return (f"{n} credit card benefits", [f"{n} reward points value", f"how to use {n} credit card", f"{n} annual fee waiver", f"{n} lounge access", f"{n} credit card review"])
        if p == "cards": return ("credit card guides india", ["how to use credit card best", "credit card benefits list", "best use of credit card"])
    if site == "fixitravel" and p.startswith("visa/"):
        c = T(last.replace("-visa-for-indians", "")).replace("uae dubai", "dubai").replace("indonesia bali", "bali").replace("schengen europe", "schengen").title()
        cl = c.lower(); return (f"{cl} visa for indians", [f"{cl} visa fees for indians", f"{cl} visa on arrival for indians", f"is {cl} visa free for indians", f"{cl} tourist visa requirements", f"{cl} visa 2026"])
    if site == "fixiyatra" and p.startswith("yatra/"):
        hi = YATRA_HI.get(last, T(last)); en = T(last).replace(" yatra", "")
        return (f"{en} yatra", [f"{en} yatra 2026", f"{en} kaise jaye", f"{en} yatra kharcha", f"{hi} यात्रा", f"{en} darshan timing"])
    if site == "fixivideo" and last in VIDEO: return VIDEO[last]
    if site == "filedost":
        if p.startswith("kagaz/"):
            d = DOC_HI.get(last, T(last)); return (f"{d} kaise banaye", [f"{d} documents required", f"{d} online apply", f"{d} ke liye kya chahiye", f"{d} fees"])
        if p.startswith("pariksha/"):
            e = T(last).upper().replace(" GRADUATE", " graduate"); return (f"{e} eligibility", [f"{e} age limit", f"{e} exam pattern", f"{e} application fee", f"{e} syllabus hindi"])
        if p.startswith("patra/"):
            t = T(last); return (f"{t}", [f"{t} format", f"{t} in hindi", f"{t} kaise likhe"])
        if p == "age-calculator": return ("age calculator", ["age calculator for exam", "date of birth se age", "umar calculator"])
        return SITE[site]
    if site == "fixipic":
        if p.startswith("exam/"):
            e = T(last).upper().replace(" UG", " UG"); return (f"{e} photo size", [f"{e} photo resize", f"{e} signature size", f"{e} photo and signature resizer", f"{e} photo kb"])
        return (T(last), [f"{T(last)} online", "photo resize in kb", "exam photo resize"])
    if site == "fixifile":
        k = T(last); k = re.sub(r"(\d+)kb", r"\1kb", k)
        return (k, [f"{k} online free", f"{k} without upload", f"{k} on mobile", "ilovepdf alternative"])
    if site == "fixideck":
        k = T(last).replace(" ppt in hindi", " ppt in hindi"); return (k, [f"{k} download", f"{k} free", f"{k} for school project", "ai ppt maker"])
    k = T(last); return (k, [f"{k} online", f"free {k}"])


SKIP = {"about", "contact", "privacy-policy", "terms", "refund-policy", "shipping-policy", "pricing", "thanks", "privacy", "disclaimer",
        "cancellation-policy", "editorial-policy", "how-we-check", "guides", "tools", "pro", "app"}
