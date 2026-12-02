"""Shared payment/policy pages for the Fixi family (Fixikit, Fixideck, Fixifile, FileDost).
Razorpay requires on every site: Contact us, Pricing, Terms, Privacy, Cancellation & Refunds, Shipping/Delivery.
Each site keeps its own Terms/Privacy; this module adds Pricing, Refunds, Delivery and a full Contact page.
"""
from datetime import date

OWNER = "Nikhilkumar Sarweshkumar Gupta"
PLACE = "India"
BRAND = "Fixikit"
TODAY = date.today().strftime("%d %B %Y")

PRODUCTS = {
    "fixideck": {"name": "Fixideck", "url": "https://fixideck.com", "what": "AI presentation maker",
                 "free": "3 free presentations a month, up to 10 slides each",
                 "paid": [("Single", "₹29", "1 presentation, up to 20 slides, premium AI writing"),
                          ("Pack", "₹99", "5 presentations, premium AI writing, 10 AI images"),
                          ("Monthly", "₹199", "30 days of presentations (fair use), 40 AI images")]},
    "fixifile": {"name": "Fixifile", "url": "https://fixifile.com", "what": "PDF and image tools",
                 "free": "All tools with a free daily allowance",
                 "paid": [("Fixifile Pro", "₹49", "Unlimited use of all tools for 30 days, one-time")]},
    "filedost": {"name": "FileDost", "url": "https://filedost.com", "what": "Government document checklists, exam guides and Hindi application letters",
                 "free": "All tools are free", "paid": []},
    "fixikit": {"name": "Fixikit", "url": "https://fixikit.com", "what": "Home of the Fixi family of websites",
                "free": "All tools are free", "paid": []},
    "fixipic": {"name": "Fixipic", "url": "https://fixipic.com", "what": "Exam photo and signature tools",
                "free": "All tools are free", "paid": []},
    "fixicard": {"name": "Fixicard", "url": "https://fixicard.com", "what": "Biodata, resume, invitation and greeting card maker",
                 "free": "All makers and free designs, with a small Fixicard watermark", "paid": []},
    "fixibill": {"name": "Fixibill", "url": "https://fixibill.com", "what": "GST invoice, quotation, rent receipt and UPI QR maker",
                 "free": "All documents and free designs, with a small Fixibill watermark", "paid": []},
    "fixicash": {"name": "Fixicash", "url": "https://fixicash.com", "what": "Daily gold, silver, petrol, diesel, LPG and dollar rates, and everyday money calculators",
                 "free": "All rates and tools are free", "paid": []},
    "fixiwealth": {"name": "Fixiwealth", "url": "https://fixiwealth.com", "what": "Savings, investment and loan calculators for India",
                 "free": "All calculators are free", "paid": []},
    "fixivideo": {"name": "Fixivideo", "url": "https://fixivideo.com", "what": "Free in-browser video tools: compress, trim, convert, video to MP3 and GIF, screen recorder",
                 "free": "All tools are free; videos are processed on your own device", "paid": []},
    "fixiyatra": {"name": "Fixiyatra", "url": "https://fixiyatra.com", "what": "Hindi pilgrimage guides (yatra guides) and free trip-planning tools",
                 "free": "All guides and tools are free", "paid": []},
    "fixitravel": {"name": "Fixitravel", "url": "https://fixitravel.com", "what": "Visa guides for Indian passport holders and free trip budget, forex and currency tools",
                 "free": "All guides and tools are free", "paid": []},
    "fixicards": {"name": "Fixicards", "url": "https://fixicards.com", "what": "Free tools to get more value from your credit cards: best card per spend, points value, fee waivers and billing dates",
                 "free": "All tools are free", "paid": []},
    "fixitype": {"name": "Fixitype", "url": "https://fixitype.com", "what": "Free writing tools: grammar checker, paraphrasing, Hindi typing, word counter and text tools",
                 "free": "All tools are free", "paid": []},
}


def _table(rows):
    return ('<table class="ptab"><thead><tr><th>Plan</th><th>Price (INR, incl. taxes)</th><th>What you get</th></tr></thead><tbody>'
            + "".join(f"<tr><td>{a}</td><td><b>{b}</b></td><td>{c}</td></tr>" for a, b, c in rows) + "</tbody></table>")


def pages(site, email):
    """site: key of PRODUCTS. Returns {slug: (h1, description, inner_html)}."""
    p = PRODUCTS[site]
    n = p["name"]
    op = (f"<p>{n} is part of the {BRAND} family of websites, based in {PLACE}. "
          f"Payments for {BRAND} products are processed by Razorpay.</p>")

    # Pricing
    if site == "fixikit":
        body = (f"<p><b>Last updated:</b> {TODAY}</p><p>Fixikit is the home of the Fixi family of websites. "
                "Paid plans are sold on our sister products listed below. All prices are in Indian Rupees and include applicable taxes. "
                "Every plan is a one-time payment: nothing renews automatically.</p>")
        for k in ("fixideck", "fixifile", "fixitype", "fixipic", "filedost"):
            q = PRODUCTS[k]
            body += f'<h3><a href="{q["url"]}">{q["name"]}</a> — {q["what"]}</h3><p>Free: {q["free"]}.</p>'
            if q["paid"]:
                body += _table(q["paid"])
        body += op
    else:
        body = (f"<p><b>Last updated:</b> {TODAY}</p><p><b>Free:</b> {p['free']}.</p>")
        if p["paid"]:
            body += ("<p>All prices are in Indian Rupees and include applicable taxes. Every plan is a <b>one-time payment</b>; "
                     "nothing renews automatically and there is no subscription to cancel.</p>" + _table(p["paid"]) +
                     "<p>You can pay by UPI, debit or credit card, net banking or wallets through Razorpay's secure checkout. "
                     "We never see or store your card or UPI details.</p>")
        else:
            body += f"<p>{n} has no paid plans at the moment. If we add one, its price will be shown here and on the page before you pay.</p>"
        body += op

    # Refunds & cancellation
    refund = (f"<p><b>Last updated:</b> {TODAY}</p>"
              f"<p>This policy covers payments made on {n}"
              + (" and other " + BRAND + " products" if site == "fixikit" else "") + ".</p>"
              "<h3>Cancellation</h3><p>All our plans are one-time payments for digital services. They do not renew, so there is nothing to cancel. "
              "You can stop using the service at any time.</p>"
              "<h3>When you get a full refund</h3><ul>"
              "<li>Money was debited but the plan was not activated, and we cannot activate it within 48 hours of your email.</li>"
              "<li>You were charged twice for the same purchase.</li>"
              "<li>A technical fault on our side stopped the paid feature from working and we could not fix it within 48 hours.</li></ul>"
              "<h3>When refunds are not given</h3><p>Once a paid feature has been delivered and used (for example, a presentation was generated or a file was processed), "
              "the payment is not refundable, except as listed above. Dissatisfaction with AI-written wording can be fixed with the free rewrite tools.</p>"
              f"<h3>How to ask</h3><p>Email <a href=\"mailto:{email}\">{email}</a> within <b>7 days</b> of payment with your Razorpay payment ID "
              "(it starts with <code>pay_</code> and is in your payment receipt). We reply within 2 working days. "
              "Approved refunds are sent to the original payment method and usually reach you in <b>5–7 working days</b>, depending on your bank.</p>")

    # Delivery (Razorpay calls this Shipping)
    ship = (f"<p><b>Last updated:</b> {TODAY}</p>"
            f"<p>{n} sells only digital services. <b>Nothing is shipped</b> and there are no delivery charges.</p>"
            "<p>Paid plans are activated online <b>instantly</b> after a successful payment, in the same browser or account you paid from. "
            "Files you create (such as presentations or PDFs) are downloaded directly to your device.</p>"
            f"<p>If your plan is not active within 2 hours of payment, email <a href=\"mailto:{email}\">{email}</a> with your Razorpay payment ID and we will activate it or refund you.</p>")

    contact = (f"<p>We're happy to help with questions, problems with a payment, refunds, or feedback.</p>"
               f"<p><b>Email:</b> <a href=\"mailto:{email}\">{email}</a><br>We reply within 2 working days (Monday–Saturday).</p>"
               f"<p><b>Brand:</b> {BRAND}, {PLACE} — "
               '<a href="https://fixikit.com">fixikit.com</a></p>'
               "<p>For payment issues, please include your Razorpay payment ID (starts with <code>pay_</code>).</p>")

    return {
        "pricing": (f"Pricing", f"{n} prices in Indian Rupees. One-time payments by UPI, cards or net banking; nothing auto-renews.", body),
        "refund-policy": ("Cancellation & Refund Policy", f"When and how you can get a refund for a {n} payment.", refund),
        "shipping-policy": ("Shipping & Delivery Policy", f"{n} sells digital services: nothing is shipped, plans activate instantly.", ship),
        "contact": (f"Contact {n}", f"Contact {n} for help, payment questions or feedback.", contact),
    }


LINKS = [("pricing/", "Pricing"), ("refund-policy/", "Refunds & cancellation"), ("shipping-policy/", "Delivery policy"), ("contact/", "Contact")]
TABLE_CSS = ".ptab{width:100%;border-collapse:collapse;margin:12px 0 18px;font-size:15px}.ptab th,.ptab td{text-align:left;padding:10px 12px;border-bottom:1px solid rgba(0,0,0,.1);vertical-align:top}.ptab th{font-weight:600;font-size:13px;opacity:.75}"
