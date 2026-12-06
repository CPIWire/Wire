"""Render one CPI Wire edition to Instagram tiles (2160x2160 JPEG).

Usage: python3 -I tools/build_tiles.py editions/YYYY-MM-DD.json
Output: tiles/YYYY-MM-DD/00_lead.jpg ... NN_follow.jpg
Fails loudly if any text block overflows its zone.
"""
import html, json, os, sys, datetime
from playwright.sync_api import sync_playwright
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = "file://" + ROOT + "/assets/"
BG = "#0D2137"; TEAL = "#0891B2"; GREY = "#94A3B8"
PILLS = {"LEAD STORY": TEAL, "BANKING": TEAL, "MARKET": "#DC2626", "DEVELOPMENT": "#16A34A",
         "HOUSING": "#D97706", "TENANTS": "#92400E", "POLICY": "#7C3AED"}

def flag(code):
    return A + ("caricom.png" if code == "CARICOM" else f"flags/{code}.svg")

CSS = f"""
@font-face{{font-family:Lato;src:url({A}fonts/lato-latin-400-normal.woff2);font-weight:400}}
@font-face{{font-family:Lato;src:url({A}fonts/lato-latin-700-normal.woff2);font-weight:700}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:2160px;height:2160px;background:{BG};font-family:Lato,sans-serif;color:#fff;position:relative;overflow:hidden}}
.a{{position:absolute}}
.nof{{left:172px;top:94px;font-size:37px;color:{GREY}}}
.pill{{left:172px;width:389px;height:97px;border-radius:49px;display:flex;align-items:center;justify-content:center;font-size:25px;font-weight:700;box-shadow:0 8px 14px rgba(0,0,0,.35)}}
.flag{{left:603px;width:145px;height:97px;object-fit:fill;display:block}}
.ctry{{left:786px;font-size:26px;font-weight:700;color:{GREY};line-height:1.2}}
.head{{left:172px;width:1690px;font-size:90px;font-weight:700;line-height:115px;letter-spacing:-.2px}}
.body{{left:172px;width:1830px;font-size:80px;line-height:97px}}
.src{{left:172px;top:1848px;font-size:35px;color:{GREY}}}
.src b{{color:{TEAL};font-weight:700}}
.swipe{{left:172px;top:1722px;font-size:37px;font-weight:700;color:{TEAL}}}
.logo{{left:180px;top:195px;width:355px}}
.logo-sm{{left:1635px;top:1938px;width:261px}}
.date{{left:615px;top:228px;font-size:72px;color:{GREY}}}
"""

def page(inner):
    return f"<!doctype html><html><head><meta charset=utf-8><style>{CSS}</style></head><body>{inner}<img class='a logo-sm' src='{A}logo.png'></body></html>"

def story_tile(s, n=None, total=None, date=None):
    e = html.escape
    if date:
        top = f"<img class='a logo' src='{A}logo.png'><div class='a date'>{e(date)}</div>"
        py, hy, by, limit = 503, 675, 1062, 1690
        extra = "<div class='a swipe'>Swipe for more Real Estate news! &nbsp;<span style=font-size:48px;vertical-align:-3px>→</span></div>"
        cat = "LEAD STORY"
    else:
        top = f"<div class='a nof'>{n} of {total}</div>"
        py, hy, by, limit = 205, 403, 858, 1800
        extra, cat = "", s["cat"]
    inner = f"""{top}
<div class='a pill' style='top:{py}px;background:{PILLS[cat]}'>{cat}</div>
<img class='a flag' style='top:{py}px' src='{flag(s["flag"])}'>
<div class='a ctry' style='top:{py + (20 if date else 3)}px'>{e(s["country"].upper())}</div>
<div class='a head' style='top:{hy}px'>{e(s["head"])}</div>
<div class='a body' style='top:{by}px'>{e(s["body"])}</div>
{extra}
<div class='a src'>Source: <b>{e(s["src"])}</b></div>"""
    return page(inner), hy, by, limit

def follow_tile():
    return page(f"""<img class='a logo' src='{A}logo.png'>
<div class='a' style='left:172px;top:487px;font-size:129px;font-weight:700;line-height:157px'>Follow for<br>next edition's<br>stories</div>
<div class='a' style='left:172px;top:1180px;font-size:43px;line-height:54px;color:{GREY}'>New Caribbean property news every<br>Monday and Thursday on Instagram.</div>
<div class='a' style='left:172px;top:1435px;font-size:58px;font-weight:700;color:{TEAL}'>@caribbeanpropertyinvesting</div>
<div class='a' style='left:172px;top:1663px;width:756px;height:182px;border-radius:91px;background:{TEAL};display:flex;align-items:center;justify-content:center;font-size:40px;font-weight:700;color:{BG};box-shadow:0 8px 14px rgba(0,0,0,.35)'>+&nbsp;&nbsp;FOLLOW</div>
<div class='a' style='left:172px;top:1872px;font-size:35px;color:{GREY};word-spacing:6px'>#CaribbeanRealEstate &nbsp;#CPIWire &nbsp;#PropertyNews &nbsp;#CaribbeanInvesting</div>"""), 0, 0, 0

def main(path):
    ed = json.load(open(path))
    d = datetime.date.fromisoformat(ed["date"])
    pretty = d.strftime("%A, %B ") + str(d.day) + d.strftime(", %Y")
    out = os.path.join(ROOT, "tiles", ed["date"]); os.makedirs(out, exist_ok=True)
    tiles = [("00_lead", *story_tile(ed["lead"], date=pretty))]
    n = len(ed["stories"])
    for i, s in enumerate(ed["stories"], 1):
        tiles.append((f"{i:02d}_story", *story_tile(s, i, n)))
    tiles.append((f"{n+1:02d}_follow", *follow_tile()))
    errors = []
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 2160, "height": 2160})
        tmp = os.path.join(out, "_tile.html")
        for name, h, hy, by, limit in tiles:
            open(tmp, "w").write(h)
            pg.goto("file://" + tmp); pg.wait_for_timeout(300)
            if limit:
                hb = pg.eval_on_selector(".head", "e=>e.getBoundingClientRect().bottom")
                bb = pg.eval_on_selector(".body", "e=>e.getBoundingClientRect().bottom")
                if hb > by - 40: errors.append(f"{name}: headline runs into body ({hb:.0f}px)")
                if bb > limit: errors.append(f"{name}: body too long ({bb:.0f}px > {limit}px), shorten it")
            png = os.path.join(out, name + ".png")
            pg.screenshot(path=png)
            Image.open(png).convert("RGB").save(os.path.join(out, name + ".jpg"), quality=90)
            os.remove(png)
        os.remove(tmp); b.close()
    if errors:
        print("\n".join(errors)); sys.exit(1)
    print("tiles ok:", out)

if __name__ == "__main__":
    main(sys.argv[1])
