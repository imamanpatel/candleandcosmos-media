#!/usr/bin/env python3
"""Render a Candle & Cosmos feed carousel (1080x1350 PNGs, English) in the week-1 style.

Usage: python3 tools/post.py content/plan.json YYYY-MM-DD OUT_DIR
Reads that date's `post.slides` from plan.json. Slide text conventions: "MYTH: ...", "FACT: ...",
"1. Term — definition", "Term — definition", "Quiz: question A) .. B) .. C) ..", plain text.
First slide of a multi-slide post is the cover. Last slide gets the disclaimer + Save + Follow.
"""
import json, re, html, os
EMO = re.compile("[\U0001F000-\U0001FFFF☀-➿⬀-⯿️‍✅☑]")
def clean(s): return re.sub(r"\s{2,}", " ", EMO.sub("", s)).strip()
e = html.escape

BG="#0B1020"; INK="#F2F4F8"; MUTED="#A9B3C7"; ACC="#6CB8FF"; GRN="#34D399"; RED="#F87171"; CARD="#141B33"

STARS = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#FFFFFF" opacity="{o}"></circle>' for x,y,r,o in
  [(80,210,2,.5),(980,160,1.5,.6),(860,330,2,.35),(150,560,1.5,.4),(1010,720,2,.3),(60,980,1.5,.45),(940,1050,1.5,.5),(520,120,1.5,.35),(300,1180,2,.3)])
def candles():
    # small decorative candlestick row
    xs=[0,34,68,102,136]; specs=[(60,40,GRN),(48,30,RED),(70,46,GRN),(40,26,GRN),(58,36,RED)]
    out=[]
    for x,(h,b,c) in zip(xs,specs):
        out.append(f'<line x1="{x+9}" y1="{80-h}" x2="{x+9}" y2="80" stroke="{c}" stroke-width="3"></line>')
        out.append(f'<rect x="{x}" y="{80-h+ (h-b)//2}" width="18" height="{b}" rx="3" fill="{c}"></rect>')
    return '<svg aria-hidden="true" width="160" height="84" viewBox="0 0 160 84">'+"".join(out)+'</svg>'
MOON='<svg aria-hidden="true" width="64" height="64" viewBox="0 0 64 64"><path d="M44 8a26 26 0 1 0 12 34A22 22 0 0 1 44 8z" fill="#E8ECF5"></path></svg>'

def body_block(t):
    t = clean(t)
    m = re.match(r"^(MYTH|FACT|Our rule|Our take|Rule|Reminder|Fun fact|But|Market|Sky|Mon|Tue–Fri|Sat|Sun|Next week|Big news|Study 1|Study 2|Resolution)\s*:\s*(.*)$", t, re.I)
    if m:
        lab=m.group(1).upper(); txt=m.group(2)
        col = RED if lab=="MYTH" else (GRN if lab=="FACT" else ACC)
        return (f'<div style="display:flex;flex-direction:column;gap:28px">'
                f'<div style="align-self:flex-start;padding:10px 22px;border-radius:999px;border:2px solid {col};color:{col};font-size:30px;font-weight:700;letter-spacing:3px">{e(lab)}</div>'
                f'<p style="margin:0;font-size:58px;line-height:1.22;font-weight:600;color:{INK}">{e(txt)}</p></div>')
    m = re.match(r"^(\d+)\.\s*(.+?)\s+—\s+(.*)$", t)
    if m:
        return (f'<div style="display:flex;flex-direction:column;gap:26px">'
                f'<div style="font-size:120px;font-weight:800;color:{ACC};line-height:1">{e(m.group(1).zfill(2))}</div>'
                f'<h2 style="margin:0;font-size:68px;line-height:1.1;font-weight:800;color:{INK}">{e(m.group(2))}</h2>'
                f'<p style="margin:0;font-size:46px;line-height:1.3;color:{MUTED}">{e(m.group(3))}</p></div>')
    m = re.match(r"^(.+?)\s+—\s+(.*)$", t)
    if m and len(m.group(1))<40:
        return (f'<div style="display:flex;flex-direction:column;gap:26px">'
                f'<h2 style="margin:0;font-size:72px;line-height:1.1;font-weight:800;color:{INK}">{e(m.group(1))}</h2>'
                f'<p style="margin:0;font-size:48px;line-height:1.3;color:{MUTED}">{e(m.group(2))}</p></div>')
    if t.startswith("Quiz") or " A) " in t:
        parts = re.split(r"\s(?=[ABC]\) )", t)
        q = parts[0]; opts = parts[1:]
        o = "".join(f'<div style="padding:26px 32px;border-radius:20px;background:{CARD};font-size:46px;font-weight:600;color:{INK}">{e(x)}</div>' for x in opts)
        return (f'<div style="display:flex;flex-direction:column;gap:36px">'
                f'<p style="margin:0;font-size:54px;line-height:1.25;font-weight:600;color:{INK}">{e(q)}</p>'
                f'<div style="display:flex;flex-direction:column;gap:18px">{o}</div></div>')
    return f'<p style="margin:0;font-size:60px;line-height:1.22;font-weight:600;color:{INK}">{e(t)}</p>'

def slide(post, i, n):
    t = post["slides"][i]
    top = (f'<div style="display:flex;justify-content:space-between;align-items:center">'
           f'<div style="display:flex;align-items:center;gap:14px;font-size:26px;font-weight:700;letter-spacing:4px;color:{MUTED}">'
           f'<span style="width:14px;height:14px;border-radius:50%;background:{ACC};display:inline-block"></span>CANDLE &amp; COSMOS</div>'
           + (f'<div style="font-size:26px;font-weight:600;color:{MUTED}">{i+1:02d} / {n:02d}</div>' if n>1 else '') + '</div>')
    if i==0 and n>1:
        mid = (f'<div style="display:flex;flex-direction:column;gap:36px">{MOON}'
               f'<h1 style="margin:0;font-size:92px;line-height:1.05;font-weight:800;color:{INK};letter-spacing:-1px">{e(clean(t))}</h1>'
               f'<div style="width:120px;height:8px;border-radius:4px;background:{ACC}"></div></div>')
    else:
        mid = body_block(t)
    last = (i==n-1)
    foot_r = ("Save + Follow" if last else "Swipe")
    arrow = '' if last else f'<svg aria-hidden="true" width="34" height="22" viewBox="0 0 34 22"><path d="M2 11h28M21 2l9 9-9 9" stroke="{ACC}" stroke-width="3.5" fill="none" stroke-linecap="round" stroke-linejoin="round"></path></svg>'
    disc = (f'<p style="margin:0;font-size:24px;line-height:1.35;color:{MUTED}">Education only. Not SEBI-registered investment advice. No buy/sell calls.</p>' if last else '')
    foot = (f'<div style="display:flex;flex-direction:column;gap:22px">{disc}'
            f'<div style="display:flex;justify-content:space-between;align-items:flex-end">'
            f'<div style="display:flex;flex-direction:column;gap:14px">{candles()}<div style="font-size:30px;font-weight:700;color:{INK}">@candleandcosmos</div></div>'
            f'<div style="display:flex;align-items:center;gap:14px;font-size:30px;font-weight:700;color:{ACC}">{e(foot_r)}{arrow}</div></div></div>')
    return (f'<div style="position:relative;width:1080px;height:1350px;flex:none;box-sizing:border-box;padding:80px 80px 72px;background:{BG};'
            f'display:flex;flex-direction:column;justify-content:space-between;overflow:hidden;font-family:Inter,system-ui,sans-serif">'
            f'<svg aria-hidden="true" width="1080" height="1350" viewBox="0 0 1080 1350" style="position:absolute;left:0;top:0">{STARS}</svg>'
            f'<div style="position:relative;display:flex;flex-direction:column;justify-content:space-between;height:100%">{top}{mid}{foot}</div></div>')


def main():
    import sys, asyncio, shutil
    plan, date, out = sys.argv[1], sys.argv[2], sys.argv[3]
    D = json.load(open(plan)); d = next(x for x in D if x["date"] == date); p = d["post"]; n = len(p["slides"])
    os.makedirs(out, exist_ok=True)
    async def go():
        from playwright.async_api import async_playwright
        exe = shutil.which("google-chrome") or shutil.which("chromium")
        async with async_playwright() as pw:
            b = await pw.chromium.launch(**({"executable_path": exe} if exe else {}), args=["--no-sandbox"])
            pg = await b.new_page(viewport={"width": 1080, "height": 1350})
            for i in range(n):
                await pg.set_content(f'<!doctype html><html><head><meta charset="utf-8"><style>body{{margin:0}}</style></head><body>{slide(p, i, n)}</body></html>')
                await pg.wait_for_timeout(100)
                path = os.path.join(out, f"{i+1}.png"); await pg.screenshot(path=path); print(path)
            await b.close()
    asyncio.run(go())

if __name__ == "__main__":
    main()
