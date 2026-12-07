#!/usr/bin/env python3
"""Render Candle & Cosmos Instagram slides (1080x1350 PNG) from a JSON spec.

Usage:
  python3 tools/render.py spec.json OUT_DIR

Spec shape:
{
  "slides": [
    {"type": "cover", "kicker": "MARKET SE PEHLE", "title": "Tue, 8 Dec", "sub": "Global cues + aaj ki khabrein",
     "chip": {"label": "MOOD: POSITIVE", "tone": "up|down|flat"}},
    {"type": "table", "heading": "Global cues", "rows": [
        {"label": "GIFT Nifty", "value": "24,612", "change": "+0.42%", "tone": "up"}],
     "note": "Source: NSE IX, Investing.com · 7:45 AM IST"},
    {"type": "flows", "heading": "FII / DII (cash, provisional)", "unit": "₹ crore",
     "rows": [{"label": "FII", "value": "-1,234.56", "tone": "down"}, {"label": "DII", "value": "+2,345.67", "tone": "up"}],
     "note": "Source: NSE provisional data"},
    {"type": "bullets", "heading": "Aaj kya dekhna hai", "items": ["...", "..."], "note": "..."}
  ]
}
The last slide automatically gets the disclaimer and a "Save + Follow" footer.
"""
import html, json, os, re, sys, asyncio, shutil

BG = "#0B1020"; INK = "#F2F4F8"; MUTED = "#A9B3C7"; ACC = "#6CB8FF"
GRN = "#34D399"; RED = "#F87171"; CARD = "#141B33"; FLAT = "#CBD5E1"
TONE = {"up": GRN, "down": RED, "flat": FLAT}
e = html.escape
EMO = re.compile("[\U0001F000-\U0001FFFF☀-➿⬀-⯿️‍]")
def clean(s): return re.sub(r"\s{2,}", " ", EMO.sub("", str(s))).strip()

STARS = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#FFFFFF" opacity="{o}"></circle>' for x, y, r, o in
    [(80,210,2,.5),(980,160,1.5,.6),(860,330,2,.35),(150,560,1.5,.4),(1010,720,2,.3),(60,980,1.5,.45),(940,1050,1.5,.5),(520,120,1.5,.35),(300,1180,2,.3)])

def candles():
    xs = [0, 34, 68, 102, 136]; specs = [(60,40,GRN),(48,30,RED),(70,46,GRN),(40,26,GRN),(58,36,RED)]
    out = []
    for x, (h, b, c) in zip(xs, specs):
        out.append(f'<line x1="{x+9}" y1="{80-h}" x2="{x+9}" y2="80" stroke="{c}" stroke-width="3"></line>')
        out.append(f'<rect x="{x}" y="{80-h+(h-b)//2}" width="18" height="{b}" rx="3" fill="{c}"></rect>')
    return '<svg aria-hidden="true" width="160" height="84" viewBox="0 0 160 84">' + "".join(out) + '</svg>'

MOON = '<svg aria-hidden="true" width="64" height="64" viewBox="0 0 64 64"><path d="M44 8a26 26 0 1 0 12 34A22 22 0 0 1 44 8z" fill="#E8ECF5"></path></svg>'

def heading(t):
    return f'<h2 style="margin:0;font-size:64px;line-height:1.08;font-weight:800;color:{INK}">{e(clean(t))}</h2>'

def note(t):
    return f'<p style="margin:0;font-size:24px;line-height:1.35;color:{MUTED}">{e(clean(t))}</p>' if t else ''

def mid_cover(s):
    chip = ""
    if s.get("chip"):
        c = TONE.get(s["chip"].get("tone", "flat"), FLAT)
        chip = (f'<div style="align-self:flex-start;padding:12px 26px;border-radius:999px;border:2px solid {c};color:{c};'
                f'font-size:32px;font-weight:700;letter-spacing:3px">{e(clean(s["chip"]["label"]))}</div>')
    return (f'<div style="display:flex;flex-direction:column;gap:30px">{MOON}'
            f'<div style="font-size:32px;font-weight:700;letter-spacing:6px;color:{ACC}">{e(clean(s.get("kicker","")))}</div>'
            f'<h1 style="margin:0;font-size:104px;line-height:1.0;font-weight:800;color:{INK};letter-spacing:-1px">{e(clean(s["title"]))}</h1>'
            f'<p style="margin:0;font-size:44px;line-height:1.25;color:{MUTED}">{e(clean(s.get("sub","")))}</p>{chip}</div>')

def mid_table(s):
    rows = ""
    for r in s["rows"]:
        c = TONE.get(r.get("tone", "flat"), FLAT)
        rows += (f'<div style="display:flex;justify-content:space-between;align-items:center;padding:24px 30px;border-radius:20px;background:{CARD}">'
                 f'<span style="font-size:38px;font-weight:600;color:{INK}">{e(clean(r["label"]))}</span>'
                 f'<span style="display:flex;gap:26px;align-items:baseline"><span style="font-size:38px;font-weight:700;color:{INK}">{e(clean(r.get("value","")))}</span>'
                 f'<span style="font-size:36px;font-weight:700;color:{c};min-width:150px;text-align:right">{e(clean(r.get("change","")))}</span></span></div>')
    return (f'<div style="display:flex;flex-direction:column;gap:30px">{heading(s["heading"])}'
            f'<div style="display:flex;flex-direction:column;gap:14px">{rows}</div>{note(s.get("note"))}</div>')

def mid_flows(s):
    rows = ""
    for r in s["rows"]:
        c = TONE.get(r.get("tone", "flat"), FLAT)
        word = {"up": "NET BUY", "down": "NET SELL"}.get(r.get("tone"), "NET")
        rows += (f'<div style="display:flex;flex-direction:column;gap:10px;padding:34px 36px;border-radius:24px;background:{CARD}">'
                 f'<div style="display:flex;justify-content:space-between"><span style="font-size:40px;font-weight:800;color:{INK}">{e(clean(r["label"]))}</span>'
                 f'<span style="font-size:28px;font-weight:700;letter-spacing:3px;color:{c}">{word}</span></div>'
                 f'<div style="font-size:84px;font-weight:800;color:{c};line-height:1.05">{e(clean(r["value"]))}</div></div>')
    unit = f'<div style="font-size:30px;color:{MUTED}">{e(clean(s.get("unit","")))}</div>' if s.get("unit") else ""
    return (f'<div style="display:flex;flex-direction:column;gap:28px">{heading(s["heading"])}{unit}'
            f'<div style="display:flex;flex-direction:column;gap:18px">{rows}</div>{note(s.get("note"))}</div>')

def mid_bullets(s):
    items = "".join(
        f'<div style="display:flex;gap:22px;align-items:flex-start"><span style="flex:none;width:16px;height:16px;margin-top:20px;border-radius:50%;background:{ACC}"></span>'
        f'<p style="margin:0;font-size:44px;line-height:1.28;font-weight:600;color:{INK}">{e(clean(t))}</p></div>' for t in s["items"])
    return (f'<div style="display:flex;flex-direction:column;gap:34px">{heading(s["heading"])}'
            f'<div style="display:flex;flex-direction:column;gap:28px">{items}</div>{note(s.get("note"))}</div>')

MID = {"cover": mid_cover, "table": mid_table, "flows": mid_flows, "bullets": mid_bullets}

def slide(s, i, n):
    top = (f'<div style="display:flex;justify-content:space-between;align-items:center">'
           f'<div style="display:flex;align-items:center;gap:14px;font-size:26px;font-weight:700;letter-spacing:4px;color:{MUTED}">'
           f'<span style="width:14px;height:14px;border-radius:50%;background:{ACC};display:inline-block"></span>CANDLE &amp; COSMOS</div>'
           + (f'<div style="font-size:26px;font-weight:600;color:{MUTED}">{i+1:02d} / {n:02d}</div>' if n > 1 else '') + '</div>')
    last = i == n - 1
    arrow = '' if last else (f'<svg aria-hidden="true" width="34" height="22" viewBox="0 0 34 22"><path d="M2 11h28M21 2l9 9-9 9" '
                             f'stroke="{ACC}" stroke-width="3.5" fill="none" stroke-linecap="round" stroke-linejoin="round"></path></svg>')
    disc = (f'<p style="margin:0;font-size:24px;line-height:1.35;color:{MUTED}">Information only, not a forecast. '
            f'Not SEBI-registered investment advice. No buy/sell calls.</p>' if last else '')
    foot = (f'<div style="display:flex;flex-direction:column;gap:22px">{disc}<div style="display:flex;justify-content:space-between;align-items:flex-end">'
            f'<div style="display:flex;flex-direction:column;gap:14px">{candles()}<div style="font-size:30px;font-weight:700;color:{INK}">@candleandcosmos</div></div>'
            f'<div style="display:flex;align-items:center;gap:14px;font-size:30px;font-weight:700;color:{ACC}">{"Save + Follow" if last else "Swipe"}{arrow}</div></div></div>')
    return (f'<div style="position:relative;width:1080px;height:1350px;box-sizing:border-box;padding:80px 80px 72px;background:{BG};'
            f'display:flex;flex-direction:column;overflow:hidden;font-family:Inter,system-ui,sans-serif">'
            f'<svg aria-hidden="true" width="1080" height="1350" viewBox="0 0 1080 1350" style="position:absolute;left:0;top:0">{STARS}</svg>'
            f'<div id="c" style="position:relative;display:flex;flex-direction:column;justify-content:space-between;height:100%;gap:24px">{top}{MID[s["type"]](s)}{foot}</div></div>')

async def render(spec, out_dir):
    from playwright.async_api import async_playwright
    os.makedirs(out_dir, exist_ok=True)
    n = len(spec["slides"]); paths = []
    exe = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
    async with async_playwright() as p:
        kw = {"args": ["--no-sandbox"]}
        if exe: kw["executable_path"] = exe
        b = await p.chromium.launch(**kw)
        pg = await b.new_page(viewport={"width": 1080, "height": 1350})
        for i, s in enumerate(spec["slides"]):
            await pg.set_content(f'<!doctype html><html><head><meta charset="utf-8"><style>body{{margin:0}}</style></head><body>{slide(s, i, n)}</body></html>')
            await pg.wait_for_timeout(100)
            # overflow guard: content must fit the 1350px frame
            over = await pg.evaluate("(()=>{const c=document.getElementById('c');return c.scrollHeight-c.clientHeight})()")
            if over > 2: print(f"OVERFLOW slide {i+1} by {over}px — shorten text and re-render", file=sys.stderr)
            path = os.path.join(out_dir, f"{i+1}.png"); await pg.screenshot(path=path); paths.append(path)
        await b.close()
    return paths

if __name__ == "__main__":
    spec = json.load(open(sys.argv[1])); out = sys.argv[2]
    for p in asyncio.run(render(spec, out)): print(p)
