"""Build the CPI Wire website from editions/*.json (only status == "published").

Usage: python3 -I tools/build_site.py [--preview YYYY-MM-DD]
  --preview also renders that edition (any status) to preview.html for approval.
Writes: index.html (latest edition + archive), e/YYYY-MM-DD.html per edition, feed.json.
"""
import glob, html, json, os, sys, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://cpiwire.github.io/Wire/"
CAT = {"POLICY": ("#2D7C97", "#fff"), "MARKET": ("#4CA3D9", "#152430"), "DEVELOPMENT": ("#C7DB2E", "#152430"),
       "BANKING": ("#152430", "#fff"), "HOUSING": ("#152430", "#fff"), "TENANTS": ("#152430", "#fff")}
e = html.escape

def pretty(d):
    d = datetime.date.fromisoformat(d)
    return d.strftime("%A, %B ") + str(d.day) + d.strftime(", %Y")

def flag(code, base):
    return f"{base}assets/{'caricom.png' if code == 'CARICOM' else 'flags/' + code + '.svg'}"

CSS = """
@font-face{font-family:Poppins;src:url(BASEassets/fonts/poppins-latin-700-normal.woff2);font-weight:700}
@font-face{font-family:Poppins;src:url(BASEassets/fonts/poppins-latin-800-normal.woff2);font-weight:800}
@font-face{font-family:Lato;src:url(BASEassets/fonts/lato-latin-400-normal.woff2);font-weight:400}
@font-face{font-family:Lato;src:url(BASEassets/fonts/lato-latin-700-normal.woff2);font-weight:700}
:root{--navy:#152430;--blue:#4CA3D9;--teal:#2D7C97;--lime:#C7DB2E;--paper:#F4F7F8;--card:#fff;--ink:#152430;--dim:#5C7078;--line:#DCE4E7}
*{box-sizing:border-box}html,body{margin:0}
body{background:var(--paper);color:var(--ink);font:16px/1.6 Lato,system-ui,sans-serif;-webkit-font-smoothing:antialiased}
a{color:var(--teal)}
.wrap{max-width:1080px;margin:0 auto;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px))}
header{background:var(--navy);color:#fff}
.mast{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:16px;padding-block:22px}
.mast img{height:64px;display:block}
.ed{text-align:right;font-size:14px;color:#B9C7CE}.ed strong{display:block;font:700 18px/1.3 Poppins,sans-serif;color:#fff}
.tag{background:var(--navy);color:#B9C7CE;border-top:1px solid rgba(255,255,255,.08)}
.tag .wrap{padding-block:10px;font-size:14px}
.num{background:var(--teal);color:#fff}
.num .wrap{display:grid;grid-template-columns:auto minmax(0,1fr);gap:8px 28px;align-items:center;padding-block:22px}
.num .v{font:800 56px/1 Poppins,sans-serif;color:var(--lime)}
.num .k{font:700 12px/1 Lato,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:#D8ECF2;margin-bottom:6px}
.num p{margin:0;max-width:62ch}.num a{color:#fff}
@media(max-width:560px){.num .wrap{grid-template-columns:1fr}.ed{text-align:left}}
main{padding-block:28px 48px;display:grid;gap:16px}
.story{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:22px 24px;display:grid;grid-template-columns:72px minmax(0,1fr);gap:4px 20px}
.story.lead{border:2px solid var(--navy);padding:28px}
.story .fl{width:72px;height:48px;object-fit:cover;border-radius:3px;box-shadow:0 0 0 1px var(--line);grid-row:1/span 6}
.story>*:not(.fl){grid-column:2;min-width:0}
@media(max-width:560px){.story{grid-template-columns:1fr}.story .fl{grid-row:auto;width:54px;height:36px}.story>*:not(.fl){grid-column:1}}
.meta{display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center;font:700 12px/1 Lato,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:var(--dim)}
.pill{padding:6px 12px;border-radius:99px}
.story h2{font:800 22px/1.3 Poppins,sans-serif;margin:8px 0 4px;text-wrap:balance}
.story.lead h2{font-size:30px}
.story p{margin:0 0 10px;max-width:70ch}
.take{border-left:4px solid var(--lime);background:#F7FAE6;padding:10px 14px;border-radius:0 6px 6px 0;margin-bottom:10px;max-width:70ch}
.take b{display:block;font:700 11px/1 Lato,sans-serif;letter-spacing:.12em;text-transform:uppercase;color:var(--teal);margin-bottom:6px}
.src{font-size:14px;color:var(--dim)}.src a{font-weight:700;text-decoration:none}
h3{font:700 20px/1.3 Poppins,sans-serif;margin:24px 0 4px}
.arch{list-style:none;margin:0;padding:0;background:var(--card);border:1px solid var(--line);border-radius:10px}
.arch li{border-bottom:1px solid var(--line)}.arch li:last-child{border:0}
.arch a{display:flex;justify-content:space-between;gap:12px;padding:14px 18px;text-decoration:none;color:var(--ink)}
.arch span{color:var(--dim);font-size:14px;min-width:0}
footer{background:var(--navy);color:#B9C7CE;font-size:14px}
footer .wrap{padding-block:22px;display:flex;flex-wrap:wrap;gap:8px 24px;justify-content:space-between}
footer a{color:var(--lime);font-weight:700;text-decoration:none}
"""

RESIZE = """<script>(function(){function s(){try{parent.postMessage({cpiwire:document.documentElement.scrollHeight},'*')}catch(e){}}
addEventListener('load',s);addEventListener('resize',s);new ResizeObserver(s).observe(document.body)})();</script>"""

def card(s, base, lead=False):
    bg, fg = CAT.get(s["cat"], CAT["POLICY"])
    return f"""<article class="story{' lead' if lead else ''}">
<img class="fl" src="{flag(s['flag'], base)}" alt="">
<div class="meta"><span>{e(s['country'])}</span><span class="pill" style="background:{bg};color:{fg}">{'Lead · ' if lead else ''}{e(s['cat'].title())}</span></div>
<h2>{e(s['head'])}</h2><p>{e(s['body'])}</p>
<div class="take"><b>CPI Take</b>{e(s['take'])}</div>
<div class="src">Source: <a href="{e(s['url'])}" target="_blank" rel="noopener">{e(s['src'])} ↗</a></div></article>"""

def render(ed, editions, base, title_suffix=""):
    w = ed["wire_number"]
    stories = card(ed["lead"], base, True) + "".join(card(s, base) for s in ed["stories"])
    arch = "".join(f'<li><a href="{base}e/{x["date"]}.html"><b>{pretty(x["date"])}</b><span>{e(x["lead"]["head"])}</span></a></li>' for x in editions[:30])
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>CPI Wire · {pretty(ed['date'])}{title_suffix}</title>
<meta name="description" content="{e(ed['lead']['head'])}. Caribbean property intelligence from Caribbean Property Investing.">
<meta property="og:title" content="CPI Wire · {e(ed['lead']['head'])}"><meta property="og:image" content="{SITE}tiles/{ed['date']}/00_lead.jpg">
<style>{CSS.replace('BASE', base)}</style></head><body>
<header><div class="wrap mast"><img src="{base}assets/logo.png" alt="Caribbean Property Investing Wire">
<div class="ed"><strong>{pretty(ed['date'])}</strong>{1 + len(ed['stories'])} stories · New editions Monday &amp; Thursday</div></div>
<div class="tag"><div class="wrap">Caribbean property intelligence for investors: what happened, and what it means.</div></div></header>
<section class="num"><div class="wrap"><div class="v">{e(w['value'])}</div>
<div><div class="k">The Wire Number</div><p>{e(w['label'])} <a href="{e(w['url'])}" target="_blank" rel="noopener">{e(w['src'])}</a></p></div></div></section>
<main class="wrap">{stories}
<h3>Past editions</h3><ul class="arch">{arch}</ul></main>
<footer><div class="wrap"><span>CPI Wire by <a href="https://www.caribbeanpropertyinvesting.com" target="_blank" rel="noopener">Caribbean Property Investing</a>. Summaries and CPI Takes are written by CPI; follow each source for the full report. Not financial or legal advice.</span>
<a href="https://www.instagram.com/caribbeanpropertyinvesting/" target="_blank" rel="noopener">@caribbeanpropertyinvesting</a></div></footer>
{RESIZE}</body></html>"""

def main():
    eds = [json.load(open(p)) for p in sorted(glob.glob(os.path.join(ROOT, "editions", "*.json")), reverse=True)]
    pub = [x for x in eds if x.get("status") == "published"]
    os.makedirs(os.path.join(ROOT, "e"), exist_ok=True)
    for x in pub:
        open(os.path.join(ROOT, "e", x["date"] + ".html"), "w").write(render(x, pub, "../"))
    if pub:
        open(os.path.join(ROOT, "index.html"), "w").write(render(pub[0], pub, ""))
        json.dump([{"date": x["date"], "lead": x["lead"]["head"], "url": f"{SITE}e/{x['date']}.html"} for x in pub],
                  open(os.path.join(ROOT, "feed.json"), "w"), indent=1)
    if "--preview" in sys.argv:
        d = sys.argv[sys.argv.index("--preview") + 1]
        x = next(y for y in eds if y["date"] == d)
        tiles = sorted(os.listdir(os.path.join(ROOT, "tiles", d)))
        strip = "<h3>Instagram tiles (review)</h3><div style='display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:10px'>" + "".join(f"<a href='tiles/{d}/{t}' target='_blank'><img src='tiles/{d}/{t}' style='width:100%;border-radius:6px;display:block' alt=''></a>" for t in tiles if t.endswith('.jpg')) + "</div>"
        page = render(x, [x] + pub, "", " (preview)").replace("<h3>Past editions</h3>", strip + "<h3>Past editions</h3>")
        open(os.path.join(ROOT, "preview.html"), "w").write(page)
    print("site ok:", len(pub), "published")

if __name__ == "__main__":
    main()
