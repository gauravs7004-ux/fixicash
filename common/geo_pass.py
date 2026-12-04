"""GEO + technical SEO pass for any built static site (run after the site's own build/SEO passes).

  python3 geo_pass.py <site-name> <dist-dir>

Adds, only where missing:
  * llms.txt  - a plain map of the site for AI answer engines (title + one-line summary per page)
  * robots.txt - an explicit "welcome" group for AI search crawlers (copies the site's own Disallow rules) + Sitemap line
  * og:image / twitter:image on pages without one (site default from the home page)
  * WebPage JSON-LD on indexable pages that carry no structured data at all
Never rewrites existing content, titles or descriptions.
"""
import html, json, os, re, sys

AI_BOTS = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User", "PerplexityBot",
           "Perplexity-User", "Google-Extended", "Applebot-Extended", "Bingbot", "DuckAssistBot"]
MARK = "<!--geo-pass-->"
GSC_FILE = "google5a5eee99af298820.html"  # owner's Search Console HTML-file verification token (same Google account for every site)
SKIP_DIRS = {"assets", "netlify", "node_modules", "og", "fonts", ".git", "img", "images", "static", "api"}


def g(t, rx):
    m = re.search(rx, t, re.I | re.S); return html.unescape(m.group(1)).strip() if m else ""


def meta(t, key):
    return g(t, rf'<meta[^>]+(?:name|property)=["\']{re.escape(key)}["\'][^>]+content=["\']([^"\']*)') or \
           g(t, rf'<meta[^>]+content=["\']([^"\']*)["\'][^>]+(?:name|property)=["\']{re.escape(key)}["\']')


def pages(root):
    for dp, dn, fn in os.walk(root):
        dn[:] = sorted(x for x in dn if x not in SKIP_DIRS and not x.startswith("."))
        for f in sorted(fn):
            if not f.endswith(".html") or f.startswith("google") or f in ("404.html",): continue
            p = os.path.join(dp, f); rel = "/" + os.path.relpath(p, root)
            if rel.endswith("/index.html"): rel = rel[:-10]
            elif rel == "/index.html": rel = "/"
            yield rel, p


def indexable(t):
    return "<head" in t and not re.search(r'<meta[^>]+name=["\']robots["\'][^>]+noindex', t, re.I) and not re.search(r'http-equiv=["\']refresh', t, re.I)


def main(site, root):
    root = os.path.abspath(root); home_p = os.path.join(root, "index.html")
    home = open(home_p, encoding="utf-8", errors="ignore").read() if os.path.isfile(home_p) else ""
    canon = g(home, r'<link[^>]+rel=["\']canonical["\'][^>]+href=["\']([^"\']+)') or meta(home, "og:url")
    origin = re.match(r"(https?://[^/]+)", canon).group(1) if canon else ""
    brand = meta(home, "og:site_name") or g(home, r"<title[^>]*>(.*?)</title>").split("|")[-1].split("—")[0].strip() or site
    def_img = meta(home, "og:image") or (origin + "/assets/og.png" if origin and os.path.isfile(os.path.join(root, "assets", "og.png")) else "")
    lang0 = g(home, r'<html[^>]+lang=["\']([^"\']+)') or "en"
    stats = {"og": 0, "ld": 0}; rows = []
    for rel, p in pages(root):
        t = open(p, encoding="utf-8", errors="ignore").read()
        if not indexable(t): continue
        title = g(t, r"<title[^>]*>(.*?)</title>"); desc = meta(t, "description")
        url = g(t, r'<link[^>]+rel=["\']canonical["\'][^>]+href=["\']([^"\']+)') or (origin + rel)
        rows.append((rel, title, desc, url))
        if MARK in t: continue
        add = ""
        if def_img and not re.search(r'property=["\']og:image["\']', t):
            add += f'<meta property="og:image" content="{html.escape(def_img)}">'; stats["og"] += 1
            if not re.search(r'name=["\']twitter:image', t): add += f'<meta name="twitter:image" content="{html.escape(def_img)}">'
            if not re.search(r'name=["\']twitter:card', t): add += '<meta name="twitter:card" content="summary_large_image">'
        if title and not re.search(r'application/ld\+json', t, re.I):
            lang = g(t, r'<html[^>]+lang=["\']([^"\']+)') or lang0
            ld = {"@context": "https://schema.org", "@type": "WebPage", "name": title, "url": url, "inLanguage": lang,
                  "isPartOf": {"@type": "WebSite", "name": brand, "url": origin + "/"}}
            if desc: ld["description"] = desc
            add += '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + "</script>"; stats["ld"] += 1
        if add:
            t = re.sub(r"</head>", MARK + add + "</head>", t, count=1, flags=re.I)
            open(p, "w", encoding="utf-8").write(t)
    gp = os.path.join(root, GSC_FILE)
    if not os.path.exists(gp): open(gp, "w").write("google-site-verification: " + GSC_FILE)
    # llms.txt
    lp = os.path.join(root, "llms.txt")
    if not os.path.exists(lp) and rows:
        hd = meta(home, "description"); groups = {}
        for rel, title, desc, url in rows:
            if rel == "/" or re.search(r"(privacy|terms|refund|shipping|cancellation|disclaimer|contact|thanks|pricing)", rel): continue
            parts = rel.strip("/").split("/"); key = parts[0] if len(parts) > 1 else ""
            groups.setdefault(key, []).append((title, desc, url))
        out = [f"# {brand}", "", f"> {hd}" if hd else "", "", f"Site: {origin}/", ""]
        n = 0
        for key in sorted(groups, key=lambda k: (k != "", -len(groups[k]))):
            out.append(f"## {'Main pages' if key == '' else key.replace('-', ' ').title()}"); out.append("")
            for title, desc, url in groups[key][:60]:
                out.append(f"- [{title.split(' | ')[0]}]({url})" + (f": {desc}" if desc else "")); n += 1
            out.append("")
            if n > 400: break
        open(lp, "w", encoding="utf-8").write("\n".join(out).replace("\n\n\n", "\n\n").strip() + "\n")
    # robots.txt
    rp = os.path.join(root, "robots.txt")
    rt = open(rp, encoding="utf-8").read() if os.path.isfile(rp) else "User-agent: *\nAllow: /\n"
    if "OAI-SearchBot" not in rt:
        dis, star = [], False
        for l in rt.splitlines():
            s = l.strip()
            if s.lower().startswith("user-agent:"): star = s.split(":", 1)[1].strip() == "*"
            elif star and s.lower().startswith("disallow:") and s.split(":", 1)[1].strip(): dis.append(s)
        rt = rt.rstrip() + "\n\n# AI search and answer engines are welcome to read and cite this site\n" + \
             "".join(f"User-agent: {b}\n" for b in AI_BOTS) + "Allow: /\n" + "".join(d + "\n" for d in dis)
    if origin and "sitemap:" not in rt.lower() and os.path.isfile(os.path.join(root, "sitemap.xml")):
        rt = rt.rstrip() + f"\n\nSitemap: {origin}/sitemap.xml\n"
    open(rp, "w", encoding="utf-8").write(rt)
    print(f"{site}: geo pass — {len(rows)} pages, og:image +{stats['og']}, WebPage schema +{stats['ld']}, llms.txt {'ok' if os.path.exists(lp) else '-'}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
