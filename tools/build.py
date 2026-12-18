"""Builds the static pages search engines index: one page per review (r/),
list (l/) and Recommends pick (p/), plus sitemap.xml and robots.txt.
Run from the repository root after changing reviews.json, lists.json or the
RECS list in index.html:  python3 tools/build.py"""
import json, re, html, os, shutil
SITE = "https://critmancer-library.github.io"
E = html.escape
MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
fd = lambda s: f"{int(s[8:10])} {MON[int(s[5:7])-1]} {s[:4]}"
sc = lambda n: (f"{n/10:.1f}").rstrip("0").rstrip(".")
slug = lambda s: re.sub(r"[^a-z0-9]+", "-", re.sub(r"['’]", "", s.lower())).strip("-")

def js_array(src, name):
    body = re.search(r"const " + name + r"=\[(.*?)\n\];", src, re.S).group(1)
    body = re.sub(r'([{,]\s*)([a-z]+):"', r'\1"\2":"', body)
    return json.loads("[" + body + "]")

PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · Critmancer Library</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article"><meta property="og:site_name" content="Critmancer Library">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{img}">
<meta name="twitter:card" content="summary">
<link rel="icon" href="../avatar.webp">
<link href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Inter:wght@400;600;700&display=swap" rel="stylesheet">
<style>
:root{{color-scheme:dark}}*{{box-sizing:border-box}}
body{{margin:0;background:radial-gradient(ellipse 900px 420px at 50% -120px,#3a2a0e66,transparent 70%),#0b0a08;color:#ece6da;font:16px/1.65 Inter,system-ui,sans-serif}}
main{{max-width:720px;margin:0 auto;padding:20px 18px 48px}}
a{{color:#d4af5a}}nav{{display:flex;align-items:center;gap:10px;margin-bottom:22px}}nav img{{width:34px;height:34px;border-radius:50%;border:1.5px solid #d4af5a}}nav a{{color:#ece6da;text-decoration:none;font-weight:700}}nav span{{color:#d4af5a}}
header{{display:grid;grid-template-columns:auto 1fr;gap:16px;align-items:end;margin-bottom:8px}}
header img{{width:96px;height:136px;object-fit:cover;border-radius:8px;box-shadow:0 8px 24px #000a}}
h1{{margin:0;font-size:26px;line-height:1.2}}.m{{color:#9d9583;font-size:14px;margin-top:4px}}
.sc{{display:inline-block;margin-top:8px;font-family:"Bebas Neue",Impact,sans-serif;font-size:26px;color:#16120a;background:#d4af5a;border-radius:8px;padding:0 10px}}
h2{{font-size:14px;color:#d4af5a;margin:24px 0 4px}}p{{margin:0 0 10px;white-space:pre-line}}
blockquote{{margin:22px 0 0;padding:12px 14px;border-left:3px solid #d4af5a;background:#15120d;font-style:italic;color:#e8ceaa}}
ol,ul{{padding-left:26px}}li{{padding:4px 0;border-bottom:1px solid #2a241a}}
.btns{{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0}}.btns a{{padding:8px 14px;border-radius:18px;border:1px solid #2a241a;text-decoration:none;color:#ece6da;font-size:14px;font-weight:600}}.btns a.yt{{background:#c4302b;border-color:#c4302b}}.btns a.ig{{background:linear-gradient(45deg,#f09433,#dc2743 50%,#bc1888);border-color:#c13584}}.btns a.tk{{background:#000;border-color:#25f4ee;box-shadow:2px 2px 0 #fe2c55}}
footer{{color:#9d9583;font-size:13px;margin-top:30px}}
</style>
<script data-goatcounter="https://critmancer.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
</head><body><main>
<nav><img src="../avatar.webp" alt=""><a href="../">Critmancer <span>Library</span></a></nav>
{body}
<div class="btns">{btns}<a href="../#{anchor}">Open in the Library</a></div>
<footer>Critmancer · <a href="https://www.tiktok.com/@critmancer">TikTok</a> · <a href="https://www.instagram.com/critmancer">Instagram</a> · <a href="https://www.youtube.com/@critmanceryt">YouTube</a></footer>
</main></body></html>
"""

def write(path, title, desc, img, body, btns, anchor):
    url = f"{SITE}/{path}"
    with open(path, "w", encoding="utf-8") as f:
        f.write(PAGE.format(title=E(title), desc=E(desc[:155]), url=url, img=img, body=body, btns=btns, anchor=E(anchor)))
    return url

def img_tag(c):
    return f'<img src="../covers/{E(c)}.webp" alt="" width="96" height="136">' if c else "<div></div>"

def yt_btn(v, label="▶ Watch on YouTube"):
    return f'<a class="yt" href="https://www.youtube.com/shorts/{E(v)}">{label}</a>' if v else ""

def ig_btn(v, label=None):
    if not v: return ""
    return f'<a class="ig" href="https://www.instagram.com/{E(v)}/">{label or ("Watch on Instagram" if v.startswith("reel/") else "View on Instagram")}</a>'

def tk_btn(v, label=None):
    if not v: return ""
    return f'<a class="tk" href="https://www.tiktok.com/@critmancer/{E(v)}">{label or "View on TikTok"}</a>'

def main():
    for d in ("r", "l", "p"):
        shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    urls = [(SITE + "/", None)]
    cover = lambda c: f"{SITE}/covers/{c}.webp" if c else f"{SITE}/og.jpg"
    for r in json.load(open("reviews.json", encoding="utf-8")):
        secs = "".join(f"<h2>{E(n)}</h2><p>{E(b)}</p>" for n, b in r["sec"])
        q = r.get("q")
        if q: secs += f"<blockquote>“{E(q['text'])}”" + (f"<br><small>{E(q['by'])}</small>" if q["by"] else "") + "</blockquote>"
        head = (f'<header>{img_tag(r.get("c"))}<div><h1>{E(r["t"])} review</h1>'
                f'<div class="m">{E(r["p"])} · {fd(r["d"])}</div><div class="sc">{sc(r["s"])}/10</div></div></header>')
        desc = f'{r["t"]} review, {sc(r["s"])}/10. ' + (r["sec"][0][1] if r["sec"] else "")
        ld = {"@context": "https://schema.org", "@type": "Review", "name": f'{r["t"]} review', "datePublished": r["d"],
              "author": {"@type": "Person", "name": "Critmancer"}, "itemReviewed": {"@type": "VideoGame", "name": r["t"], "gamePlatform": r["p"]},
              "reviewRating": {"@type": "Rating", "ratingValue": sc(r["s"]), "bestRating": "10", "worstRating": "0"},
              "reviewBody": " ".join(b for _, b in r["sec"])}
        secs += '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + "</script>"
        urls.append((write(f'r/{r["id"]}.html', f'{r["t"]} review', desc, cover(r.get("c")), head + secs, yt_btn(r.get("yt")) + ig_btn(r.get("ig")) + tk_btn(r.get("tk")), r["id"]), r["d"]))
    groups = {}
    for l in json.load(open("lists.json", encoding="utf-8")):
        groups.setdefault(l.get("series") or l["id"], []).append(l)
    for k, ps in groups.items():
        ps.sort(key=lambda p: p.get("part", 0))
        multi = len(ps) > 1
        gid = "lists-" + k if multi else ps[0]["id"]
        title = ps[0]["sname"] if multi else ps[0]["t"]
        body = f'<header>{img_tag((ps[0].get("cv") or [None])[0])}<div><h1>{E(title)}</h1><div class="m">Critmancer Gaming List · {fd(max(p["d"] for p in ps))}</div></div></header>'
        btns = ""
        for p in ps:
            if multi: body += f'<h2>Part {p["part"]}: {E(p["t"])}</h2>'
            if p.get("tally"): body += f'<p>{E(p["tally"])}</p>'
            tag = "ol reversed" if p.get("rank") else "ol"
            body += f"<{tag}>" + "".join(f"<li>{E(i)}</li>" for i in p["items"]) + "</ol>"
            if p["hm"]: body += "<h2>Honourable mentions</h2><ul>" + "".join(f"<li>{E(i)}</li>" for i in p["hm"]) + "</ul>"
            btns += yt_btn(p.get("yt"), f'▶ Part {p["part"]} on YouTube' if multi else "▶ Watch on YouTube")
        for p in ps:
            btns += ig_btn(p.get("ig"), f'Part {p["part"]} on Instagram' if multi else None)
        for p in ps:
            btns += tk_btn(p.get("tk"), f'Part {p["part"]} on TikTok' if multi else None)
        items = [i for p in ps for i in p["items"]]
        desc = f"{title}: " + ", ".join(items[:6]) + "…"
        urls.append((write(f"l/{gid}.html", title, desc, cover((ps[0].get("cv") or [None])[0]), body, btns, gid), max(p["d"] for p in ps)))
    for x in js_array(open("index.html", encoding="utf-8").read(), "RECS"):
        pid = "rec-" + slug(x["g"])
        body = (f'<header>{img_tag(x.get("c"))}<div><h1>{E(x["g"])}</h1>'
                f'<div class="m">Critmancer Recommends · {fd(x["d"])}</div></div></header><p><em>“{E(x["h"])}”</em></p>')
        for n, key in (("Why it got me", "w"), ("Who it's for", "f"), ("If this clicks, also try", "a")):
            if x.get(key): body += f"<h2>{n}</h2><p>{E(x[key])}</p>"
        desc = f'{x["g"]}: Critmancer Recommends. ' + x.get("w", x["h"])
        urls.append((write(f"p/{pid}.html", f'{x["g"]}: Critmancer Recommends', desc, cover(x.get("c")), body, yt_btn(x.get("yt")) + ig_btn(x.get("ig")) + tk_btn(x.get("tk")), pid), x["d"]))
    with open("sitemap.xml", "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        for u, d in urls: f.write(f"<url><loc>{E(u)}</loc>{'<lastmod>'+d+'</lastmod>' if d else ''}</url>\n")
        f.write("</urlset>\n")
    with open("robots.txt", "w") as f: f.write(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    print(len(urls), "URLs in sitemap")

if __name__ == "__main__":
    main()
