"""Builds everything search engines and link previews use: one page per review (r/),
list (l/), Recommends pick (p/) and 3-slide verdict (v/), a 1200x630 share image for
each (og/), 404.html, sitemap.xml and robots.txt. It also writes the real counts into
the tabs in index.html.
Run from the repository root after changing reviews.json, lists.json or the RECS/VERD
lists in index.html:  python3 tools/build.py
Share images need Pillow (pip install pillow); without it the pages fall back to covers."""
import json, re, html, os, shutil
SITE = "https://critmancer-library.github.io"
E = html.escape
MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
fd = lambda s: f"{int(s[8:10])} {MON[int(s[5:7])-1]} {s[:4]}"
sc = lambda n: (f"{n/10:.1f}").rstrip("0").rstrip(".")
slug = lambda s: re.sub(r"[^a-z0-9]+", "-", re.sub(r"['’]", "", s.lower())).strip("-")
lname = lambda t: re.sub(r"\s*[,—–-]\s*Part \d+$", "", re.sub(r"\s*\([^)]*\bPart \d+\)", "", t, flags=re.I), flags=re.I).strip()
YC, IC, TC = "https://www.youtube.com/@critmanceryt", "https://www.instagram.com/critmancer", "https://www.tiktok.com/@critmancer"

try:
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
except ImportError:
    Image = None

def js_array(src, name):
    body = re.search(r"const " + name + r"=\[(.*?)\n\];", src, re.S).group(1)
    body = re.sub(r'([{,]\s*)([a-z]+):"', r'\1"\2":"', body)
    return json.loads("[" + body + "]")

def trim(s, n=155):
    """Cut a description at a word boundary and end it with an ellipsis."""
    s = " ".join(s.split())
    if len(s) <= n: return s
    cut = s[:n - 1].rsplit(" ", 1)[0].rstrip(",;:—–- ")
    return cut + "…"

FONTS = """@font-face{{font-family:Inter;font-style:normal;font-weight:100 900;font-display:swap;src:url({r}fonts/inter-latin-wght-normal.woff2) format("woff2");unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}}
@font-face{{font-family:Inter;font-style:normal;font-weight:100 900;font-display:swap;src:url({r}fonts/inter-latin-ext-wght-normal.woff2) format("woff2");unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+1E00-1E9F,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF}}
@font-face{{font-family:"Bebas Neue";font-style:normal;font-weight:400;font-display:swap;src:url({r}fonts/bebas-neue-latin-400-normal.woff2) format("woff2")}}"""

CSS = """:root{color-scheme:dark}*{box-sizing:border-box}html{background:#0b0a08}
body{margin:0;min-height:100vh;background:radial-gradient(ellipse 900px 420px at 50% -120px,#3a2a0e66,transparent 70%),#0b0a08;color:#ece6da;font:16px/1.65 Inter,system-ui,sans-serif}
main{max-width:720px;margin:0 auto;padding:20px 18px 48px}
a{color:#d4af5a}nav{display:flex;align-items:center;gap:10px;margin-bottom:22px}nav img{width:34px;height:34px;border-radius:50%;border:1.5px solid #d4af5a}nav a{color:#ece6da;text-decoration:none;font-weight:700}nav span{color:#d4af5a}
header{display:grid;grid-template-columns:auto 1fr;gap:16px;align-items:end;margin-bottom:8px}
header img{width:96px;height:136px;object-fit:cover;border-radius:8px;box-shadow:0 8px 24px #000a}
h1{margin:0;font-size:26px;line-height:1.2}.m{color:#9d9583;font-size:14px;margin-top:4px}.hook{font-style:italic;color:#e8ceaa}
.sc{display:inline-block;margin-top:8px;font-family:"Bebas Neue",Impact,sans-serif;font-size:26px;color:#16120a;background:#d4af5a;border-radius:8px;padding:0 10px}
.st{display:inline-block;margin-top:8px;font-weight:700;font-size:13px;letter-spacing:.4px;border:1.5px solid #d4af5a;color:#d4af5a;border-radius:8px;padding:3px 10px}.st.play{background:#d4af5a;color:#16120a}.st.wait{border-color:#e9a53c;color:#e9a53c}.st.skip{border-color:#a04a3c;color:#e07a6a}
h2{font-size:14px;color:#d4af5a;margin:24px 0 4px}p{margin:0 0 10px;white-space:pre-line}
blockquote{margin:22px 0 0;padding:12px 14px;border-left:3px solid #d4af5a;background:#15120d;font-style:italic;color:#e8ceaa}
ol,ul{padding-left:26px}li{padding:4px 0;border-bottom:1px solid #2a241a}ul.tier{list-style:none;padding-left:0}
.tr{display:inline-block;width:26px;text-align:center;margin-right:10px;border-radius:6px;background:#2a2213;color:#d4af5a;font-family:"Bebas Neue",Impact,sans-serif;font-size:18px}.tr.t-S{background:#d4af5a;color:#16120a}
.btns{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0}.btns a{padding:8px 14px;border-radius:18px;border:1px solid #2a241a;text-decoration:none;color:#ece6da;font-size:14px;font-weight:600}.btns a.yt{background:#c4302b;border-color:#c4302b;color:#fff}.btns a.ig{background:linear-gradient(45deg,#c2500e,#d6213d 50%,#bc1888);border-color:#c13584;color:#fff}.btns a.tk{background:#000;border-color:#25f4ee;box-shadow:2px 2px 0 #fe2c55;color:#fff}.btns a.lib{border-color:#7d5f27;color:#d4af5a}
footer{color:#9d9583;font-size:13px;margin-top:30px}@media(pointer:coarse){footer a{display:inline-block;padding:12px 4px}}"""

GC = '<script data-goatcounter="https://critmancer.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>'

PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · Critmancer Library</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article"><meta property="og:site_name" content="Critmancer Library">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{img}">{imgsize}
<meta name="twitter:card" content="{card}">
<link rel="icon" href="../avatar.webp">
<style>
{fonts}
{css}
</style>
{gc}
</head><body><main>
<nav><img src="../avatar.webp" alt=""><a href="../">Critmancer <span>Library</span></a></nav>
{body}
<div class="btns">{btns}<a class="lib" href="../#{anchor}">Open in the Library</a></div>
<footer>Critmancer · <a href="https://www.tiktok.com/@critmancer">TikTok</a> · <a href="https://www.instagram.com/critmancer">Instagram</a> · <a href="https://www.youtube.com/@critmanceryt">YouTube</a></footer>
</main></body></html>
"""

def write(path, title, desc, img, body, btns, anchor):
    url = f"{SITE}/{path}"
    big = "/og/" in img
    with open(path, "w", encoding="utf-8") as f:
        f.write(PAGE.format(title=E(title), desc=E(trim(desc)), url=url, img=img, body=body, btns=btns, anchor=E(anchor),
                            imgsize='\n<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">' if big else "",
                            card="summary_large_image" if big else "summary", fonts=FONTS.format(r="../"), css=CSS, gc=GC))
    return url

def img_tag(c):
    return f'<img src="../covers/{E(c)}.webp" alt="" width="96" height="136">' if c else "<div></div>"

def buttons(ps, multi=False):
    """YouTube, Instagram, TikTok in that order, same colours on every page.
    Without a post link the button goes to the channel instead."""
    out = ""
    for p in ps:
        if p.get("yt"): out += f'<a class="yt" href="https://www.youtube.com/shorts/{E(p["yt"])}">▶ {"Part %d on YouTube" % p["part"] if multi else "Watch on YouTube"}</a>'
    if not any(p.get("yt") for p in ps): out += f'<a class="yt" href="{YC}">▶ YouTube channel</a>'
    for p in ps:
        v = p.get("ig")
        if v: out += f'<a class="ig" href="https://www.instagram.com/{E(v)}/">{"Part %d on Instagram" % p["part"] if multi else ("Watch on Instagram" if v.startswith("reel/") else "View on Instagram")}</a>'
    if not any(p.get("ig") for p in ps): out += f'<a class="ig" href="{IC}">Instagram profile</a>'
    for p in ps:
        if p.get("tk"): out += f'<a class="tk" href="https://www.tiktok.com/@critmancer/{E(p["tk"])}">{"Part %d on TikTok" % p["part"] if multi else "View on TikTok"}</a>'
    if not any(p.get("tk") for p in ps): out += f'<a class="tk" href="{TC}">TikTok profile</a>'
    return out

def stamp_cls(v):
    v = (v or "").lower()
    return "play" if "play" in v else "wait" if ("wait" in v or "sale" in v) else "skip"

def part_html(p):
    if p.get("tier"):
        out = f'<h2>Tier list, from {p["tier"][0]} up to {p["tier"][-1]}</h2><ul class="tier">' + "".join(f'<li><span class="tr t-{E(t)}">{E(t)}</span>{E(i)}</li>' for t, i in zip(p["tier"], p["items"])) + "</ul>"
    else:
        tag = "ol reversed" if p.get("rank") else "ol"
        out = f"<{tag}>" + "".join(f"<li>{E(i)}</li>" for i in p["items"]) + "</ol>"
    if p["hm"]: out += "<h2>Honourable mentions</h2><ul>" + "".join(f"<li>{E(i)}</li>" for i in p["hm"]) + "</ul>"
    return out

def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace("</", "<\\/") + "</script>"

# ---------- share images ----------
W, H = 1200, 630
GOLD, INK, SOFT = (212, 175, 90), (236, 230, 218), (157, 149, 131)
def _font(name, size, wght=None):
    f = ImageFont.truetype(os.path.join("tools", "fonts", name), size)
    if wght:
        try: f.set_variation_by_axes([min(32, max(14, size)), wght])
        except Exception: pass
    return f

def _rounded(im, r):
    m = Image.new("L", (im.width * 4, im.height * 4), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, m.width - 1, m.height - 1], r * 4, fill=255)
    im = im.convert("RGBA"); im.putalpha(m.resize(im.size, Image.LANCZOS)); return im

def _wrap(d, text, font, width, lines):
    words, out, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= width: cur = t
        else:
            if cur: out.append(cur)
            cur = w
    if cur: out.append(cur)
    if len(out) > lines:
        out = out[:lines]
        while d.textlength(out[-1] + "…", font=font) > width and " " in out[-1]: out[-1] = out[-1].rsplit(" ", 1)[0]
        out[-1] += "…"
    return out

AVATAR = None
def share_image(path, covers, kind, title, badge=None, sub=None, col=None):
    global AVATAR
    covers = [c for c in covers if c and os.path.exists(f"covers/{c}.webp")]
    base = Image.new("RGB", (W, H), (11, 10, 8))
    if covers:
        bg = Image.open(f"covers/{covers[0]}.webp").convert("RGB").resize((W // 8, int(W // 8 * 340 / 240)))
        bg = bg.crop((0, (bg.height - H // 8) // 2, W // 8, (bg.height - H // 8) // 2 + H // 8)).filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BILINEAR)
        base = Image.blend(base, bg, 0.42)
    shade = Image.linear_gradient("L").rotate(90).resize((W, H))
    base = Image.composite(Image.new("RGB", (W, H), (11, 10, 8)), base, shade.point(lambda v: int(60 + v * 0.65)))
    d = ImageDraw.Draw(base)
    x0 = 70
    if covers:
        cw, ch = 300, 425
        stack = covers[:3] if kind == "GAMING LIST" else covers[:1]
        for i in reversed(range(len(stack))):
            c = Image.open(f"covers/{stack[i]}.webp").convert("RGB").resize((cw, ch), Image.LANCZOS)
            if i: c = Image.blend(c, Image.new("RGB", c.size, (11, 10, 8)), 0.25 * i)
            sh = Image.new("RGBA", (cw + 80, ch + 80), (0, 0, 0, 0))
            ImageDraw.Draw(sh).rounded_rectangle([40, 48, cw + 40, ch + 48], 18, fill=(0, 0, 0, 170))
            sh = sh.filter(ImageFilter.GaussianBlur(18))
            px, py = x0 + i * 44, (H - ch) // 2
            base.paste(sh, (px - 40, py - 40), sh)
            base.paste(_rounded(c, 14), (px, py), _rounded(c, 14))
        x0 += cw + (len(stack) - 1) * 44 + 60
    tw = W - x0 - 70
    d.text((x0, 96), "CRITMANCER LIBRARY", font=_font("Inter.ttf", 22, 700), fill=GOLD)
    d.text((x0, 132), kind, font=_font("Inter.ttf", 20, 600), fill=SOFT)
    size = 92
    while True:
        f = _font("BebasNeue-Regular.ttf", size)
        lines = _wrap(d, title.upper(), f, tw, 3)
        if (len(lines) <= 2 or size <= 64) and all(d.textlength(l, font=f) <= tw for l in lines): break
        size -= 6
    y = 190
    for l in lines:
        d.text((x0, y), l, font=f, fill=INK); y += int(size * 0.98)
    y += 14
    if badge:
        bf = _font("BebasNeue-Regular.ttf", 54)
        bw = d.textlength(badge, font=bf) + 36
        d.rounded_rectangle([x0, y, x0 + bw, y + 66], 12, fill=GOLD)
        d.text((x0 + 18, y + 6), badge, font=bf, fill=(22, 18, 10)); y += 84
    if sub:
        for l in _wrap(d, sub, _font("Inter.ttf", 26, 500), tw, 2):
            d.text((x0, y), l, font=_font("Inter.ttf", 26, 500), fill=(232, 206, 170)); y += 36
    if AVATAR is None:
        AVATAR = Image.open("avatar.webp").convert("RGB").resize((56, 56), Image.LANCZOS)
        m = Image.new("L", (224, 224), 0); ImageDraw.Draw(m).ellipse([0, 0, 223, 223], fill=255); AVATAR.putalpha(m.resize((56, 56), Image.LANCZOS))
    base.paste(AVATAR, (x0, H - 56 - 52), AVATAR)
    d.text((x0 + 70, H - 56 - 52 + 14), "@critmancer", font=_font("Inter.ttf", 22, 600), fill=INK)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    base.save(path, quality=84, progressive=True)
    return f"{SITE}/{path}"

def og(path, covers, kind, title, badge=None, sub=None):
    if Image is None:
        c = next((c for c in covers if c), None)
        return f"{SITE}/covers/{c}.webp" if c else f"{SITE}/og.jpg"
    return share_image(path, covers, kind, title, badge, sub)

NOTFOUND = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Page not found · Critmancer Library</title><meta name="robots" content="noindex">
<link rel="icon" href="/avatar.webp">
<style>
{fonts}
{css}
.big{{font-family:"Bebas Neue",Impact,sans-serif;font-size:96px;line-height:1;color:#d4af5a;margin-top:30px}}
</style>
{gc}
</head><body><main>
<nav><img src="/avatar.webp" alt=""><a href="/">Critmancer <span>Library</span></a></nav>
<div class="big">404</div>
<h1>This page isn't here</h1>
<p class="m">The link may be old or mistyped. Everything I've reviewed, listed or recommended is in the Library.</p>
<div class="btns"><a class="lib" href="/">Go to the Library</a><a href="/#lists">Gaming Lists</a><a href="/#recommends">Recommends</a></div>
<footer>Critmancer · <a href="https://www.tiktok.com/@critmancer">TikTok</a> · <a href="https://www.instagram.com/critmancer">Instagram</a> · <a href="https://www.youtube.com/@critmanceryt">YouTube</a></footer>
</main></body></html>
"""

def main():
    for d in ("r", "l", "p", "v", "og"):
        shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    urls = []
    index = open("index.html", encoding="utf-8").read()
    reviews = json.load(open("reviews.json", encoding="utf-8"))
    for r in reviews:
        secs = "".join(f"<h2>{E(n)}</h2><p>{E(b)}</p>" for n, b in r["sec"])
        q = r.get("q")
        if q: secs += f"<blockquote>“{E(q['text'])}”" + (f"<br><small>{E(q['by'])}</small>" if q.get("by") else "") + "</blockquote>"
        head = (f'<header>{img_tag(r.get("c"))}<div><h1>{E(r["t"])} review</h1>'
                f'<div class="m">{fd(r["d"])} · {E(", ".join(r["p"]))}</div><div class="sc">{sc(r["s"])}/10</div></div></header>')
        desc = f'{r["t"]} review, {sc(r["s"])}/10. ' + (r["sec"][0][1] if r["sec"] else "")
        secs += ld({"@context": "https://schema.org", "@type": "Review", "name": f'{r["t"]} review', "datePublished": r["d"], "url": f'{SITE}/r/{r["id"]}.html',
                    "author": {"@type": "Person", "name": "Critmancer"}, "itemReviewed": {"@type": "VideoGame", "name": r["t"], "gamePlatform": r["p"]},
                    "reviewRating": {"@type": "Rating", "ratingValue": sc(r["s"]), "bestRating": "10", "worstRating": "0"},
                    "reviewBody": " ".join(b for _, b in r["sec"])})
        im = og(f'og/r/{r["id"]}.jpg', [r.get("c")], "REVIEW", r["t"], f'{sc(r["s"])}/10')
        urls.append((write(f'r/{r["id"]}.html', f'{r["t"]} review', desc, im, head + secs, buttons([r]), r["id"]), r["d"]))
    groups = {}
    for l in json.load(open("lists.json", encoding="utf-8")):
        groups.setdefault(l.get("series") or l["id"], []).append(l)
    for k, ps in groups.items():
        ps.sort(key=lambda p: p.get("part", 0))
        multi = len(ps) > 1
        gid = "lists-" + k if multi else ps[0]["id"]
        title = ps[0]["sname"] if multi else lname(ps[0].get("topic") or ps[0]["t"])
        covers = list(dict.fromkeys(c for p in ps for c in (p.get("cv") or [])))[:3]
        d = max(p["d"] for p in ps)
        body = f'<header>{img_tag(covers[0] if covers else None)}<div><h1>{E(title)}</h1><div class="m">Critmancer Gaming List {" + ".join(p["no"] for p in ps)} · {fd(d)}</div></div></header>'
        if not multi and not ps[0]["t"].lower().startswith(title.lower()): body += f'<p class="hook">{E(ps[0]["t"])}</p>'
        for p in ps:
            if multi: body += f'<h2>Part {p["part"]}: {E(p["t"])}</h2>'
            if p.get("tally"): body += f'<p>{E(p["tally"])}</p>'
            body += part_html(p)
        items = [i for p in ps for i in p["items"]]
        body += ld({"@context": "https://schema.org", "@type": "ItemList", "name": title, "url": f"{SITE}/l/{gid}.html", "numberOfItems": len(items),
                    "itemListElement": [{"@type": "ListItem", "position": n + 1, "name": i} for n, i in enumerate(items)]})
        desc = f"{title}: " + ", ".join(items[:6]) + (", and more." if len(items) > 6 else ".")
        npicks = f"{len(ps)} parts · {len(items)} picks" if multi else f"{len(items)} picks"
        im = og(f"og/l/{gid}.jpg", covers, "GAMING LIST", title, sub=npicks)
        urls.append((write(f"l/{gid}.html", title, desc, im, body, buttons(ps, multi), gid), d))
    recs = js_array(index, "RECS")
    for x in recs:
        pid = "rec-" + slug(x["g"])
        body = (f'<header>{img_tag(x.get("c"))}<div><h1>{E(x["g"])}</h1>'
                f'<div class="m">Critmancer Recommends · {fd(x["d"])}</div></div></header><p class="hook">“{E(x["h"])}”</p>')
        for n, key in (("Why it got me", "w"), ("Who it's for", "f"), ("If this clicks, also try", "a")):
            if x.get(key): body += f"<h2>{n}</h2><p>{E(x[key])}</p>"
        desc = f'{x["g"]}: Critmancer Recommends. ' + x.get("w", x["h"])
        im = og(f"og/p/{pid}.jpg", [x.get("c")], "CRITMANCER RECOMMENDS", x["g"], sub=f'“{x["h"]}”')
        urls.append((write(f"p/{pid}.html", f'{x["g"]}: Critmancer Recommends', desc, im, body, buttons([x]), pid), x["d"]))
    verd = js_array(index, "VERD")
    for x in verd:
        vid = "verdict-" + slug(x["g"])
        st = f'<div class="st {stamp_cls(x["v"])}">{E(x["v"])}</div>' if x.get("v") else ""
        body = (f'<header>{img_tag(x.get("c"))}<div><h1>{E(x["g"])}</h1>'
                f'<div class="m">Critmancer 3-slide verdict · {fd(x["d"])}</div>{st}</div></header><p class="hook">“{E(x["h"])}”</p>')
        for n, key in (("Play it if", "pi"), ("Skip it if", "si"), ("The verdict", "why")):
            if x.get(key): body += f"<h2>{n}</h2><p>{E(x[key])}</p>"
        if x.get("r"): body += f'<p><a href="../r/{E(x["r"])}.html">Read the full review</a></p>'
        desc = f'{x["g"]}: Critmancer\'s 3-slide verdict. ' + (f'{x["v"].capitalize()}. {x.get("why", "")}' if x.get("v") else x["h"])
        im = og(f"og/v/{vid}.jpg", [x.get("c")], "3-SLIDE VERDICT", x["g"], x.get("v"), None if x.get("v") else f'“{x["h"]}”')
        urls.append((write(f"v/{vid}.html", f'{x["g"]}: 3-slide verdict', desc, im, body, buttons([x]), vid), x["d"]))
    newest = max(d for _, d in urls)
    with open("sitemap.xml", "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        for u, d in [(SITE + "/", newest)] + urls: f.write(f"<url><loc>{E(u)}</loc><lastmod>{d}</lastmod></url>\n")
        f.write("</urlset>\n")
    with open("robots.txt", "w") as f: f.write(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    with open("404.html", "w", encoding="utf-8") as f: f.write(NOTFOUND.format(fonts=FONTS.format(r="/"), css=CSS, gc=GC))
    # Real counts in the tabs, so they're right before the data loads
    counts = {"reviews": len(reviews), "lists": len(groups), "recommends": len(recs), "verdicts": len(verd)}
    new = index
    for k, n in counts.items(): new = re.sub(r'(id="c-' + k + r'">)[^<]*(<)', r"\g<1>" + str(n) + r"\2", new)
    if new != index: open("index.html", "w", encoding="utf-8").write(new)
    print(len(urls) + 1, "URLs in sitemap;", "share images made" if Image else "no Pillow, share images skipped", counts)

if __name__ == "__main__":
    main()
