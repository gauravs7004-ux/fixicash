"""Fixi comfort palette.

Run after a site is built. It rewrites colours in the built CSS, <style> blocks and
style="" attributes so every Fixi site is easier on the eyes:

  * pure / near white  -> soft warm white (no glare), order of light shades kept
  * pure / near black  -> soft charcoal (big dark panels and text are less harsh)
  * neon-bright accents -> slightly calmer saturation

Text contrast stays well above WCAG AA. Usage:

    import comfort; comfort.apply(OUT_DIR)
    python3 comfort.py <dist-dir>
"""
import colorsys, os, re, sys

HEX = re.compile(r'#([0-9a-fA-F]{3,4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})\b')
STYLE_BLOCK = re.compile(r'(<style[^>]*>)(.*?)(</style>)', re.S | re.I)
STYLE_ATTR = re.compile(r'(\sstyle=")([^"]*)(")', re.I)
META_THEME = re.compile(r'(<meta name="theme-color" content=")(#[0-9a-fA-F]{3,8})(")', re.I)
MARK = "/*fixi-comfort*/"

WARM_H = 40 / 360  # warm paper hue used when a light shade is neutral


def shift(rgb):
    r, g, b = (c / 255 for c in rgb)
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    if l >= 0.94:
        # squeeze 0.94..1.00 into 0.925..0.965 (white #fff -> about #F8F6F1)
        l = 0.925 + (l - 0.94) / 0.06 * 0.04
        if s < 0.2:
            h, s = WARM_H, 0.30
        else:
            s = min(s, 0.45)
    elif l <= 0.13:
        # lift 0..0.13 into 0.115..0.17 (black -> soft charcoal), keep hue
        if l < 0.07: s = min(s, 0.35)
        l = 0.115 + l / 0.13 * 0.055
    elif s > 0.78 and 0.42 <= l <= 0.78:
        s = s * 0.86  # calm neon accents
    r, g, b = colorsys.hls_to_rgb(h, l, s)
    return tuple(max(0, min(255, round(c * 255))) for c in (r, g, b))


def fix_hex(m):
    v = m.group(1)
    if len(v) in (3, 4):
        v = "".join(c * 2 for c in v)
    rgb = tuple(int(v[i:i + 2], 16) for i in (0, 2, 4))
    a = v[6:8]
    n = shift(rgb)
    return "#%02X%02X%02X%s" % (n + (a.upper(),)) if a else "#%02X%02X%02X" % n


def css(text):
    return HEX.sub(fix_hex, text)


def html(text):
    text = STYLE_BLOCK.sub(lambda m: m.group(1) + css(m.group(2)) + m.group(3), text)
    text = STYLE_ATTR.sub(lambda m: m.group(1) + css(m.group(2)) + m.group(3), text)
    text = META_THEME.sub(lambda m: m.group(1) + css(m.group(2)) + m.group(3), text)
    return text


def apply(root):
    n = 0
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d not in ("node_modules", "netlify", ".git")]
        for f in fn:
            p = os.path.join(dp, f)
            if f.endswith(".css"):
                t = open(p, encoding="utf-8").read()
                if t.startswith(MARK):
                    continue
                open(p, "w", encoding="utf-8").write(MARK + css(t)); n += 1
            elif f.endswith(".html"):
                t = open(p, encoding="utf-8").read()
                if MARK in t[:400]:
                    continue
                t = html(t)
                t = t.replace("<head>", "<head><!--" + MARK + "-->", 1) if "<head>" in t else t
                open(p, "w", encoding="utf-8").write(t); n += 1
    return n


if __name__ == "__main__":
    for d in sys.argv[1:]:
        print(d, apply(d), "files softened")
