# Daily market posts — playbook

Two extra weekday posts for Instagram @candleandcosmos, on top of the planned 12:30 PM post and 7:30 PM reel.

| Post | Goes out | Task runs | Folder |
|---|---|---|---|
| Market se pehle (pre-market) | 8:30 AM IST | ~7:40 AM IST | `daily/YYYY-MM-DD/pre/` |
| Market ke baad (post-market) | 6:00 PM IST (later if FII/DII data is late) | ~5:35 PM IST | `daily/YYYY-MM-DD/post/` |

Skip Saturdays, Sundays and NSE trading holidays (check NSE's holiday list for the current year; 25 Dec 2026 is a holiday).

## Buffer

- Organization: "My organization" (`6b16c0d489210b1717909464`)
- Channel: Instagram `candleandcosmos` (`6b16f6455ead0a865d48da7e`) — never post to `debugdaisy`
- Images: `https://raw.githubusercontent.com/imamanpatel/candleandcosmos-media/main/daily/YYYY-MM-DD/<pre|post>/<n>.png`
- `metadata.instagram`: `{"type": "post", "shouldShareToFeed": true}`, `schedulingType: automatic`, `mode: customScheduled`, `dueAt` in `+05:30`
- Free plan: max 10 scheduled posts on the channel at once. If full, save as draft and say so.

## Number rule (non-negotiable)

Every number on a slide must match in **two independent sources** (e.g. NSE/BSE/NSE IX official pages, Moneycontrol, Economic Times, Business Standard, Reuters, CNBC-TV18, Investing.com). Rounding to the shown precision is fine.

- All numbers agree → schedule the post.
- Any number missing or the sources disagree → render anyway, save the Buffer post **as a draft**, and push-notify Aman with which number is unconfirmed. Never guess or estimate a figure.

## SEBI rules (non-negotiable)

- Report facts only. No "Nifty will rise/fall", no targets, support/resistance levels, entry/exit, or stocks "to watch/buy/sell".
- Pre-market "mood" chip is only a summary of the cues already shown: `MOOD: POSITIVE CUES`, `MOOD: MIXED CUES`, `MOOD: WEAK CUES`. Never a forecast.
- No individual stock call. Naming a company only when it is the news itself (e.g. results announced), stated as news.

## Pre-market carousel (4 slides)

1. `cover` — kicker `MARKET SE PEHLE`, title `Tue, 8 Dec` style, sub `Global cues + aaj ki khabrein`, mood chip (tone up/flat/down).
2. `table` "Global cues" — GIFT Nifty (level + % vs previous Nifty close), Dow Jones, Nasdaq (overnight close %), Nikkei 225 (live/opening %), Brent crude ($ + %), USD/INR. Note: sources + time checked.
3. `bullets` "Aaj ki khabrein" — 3 short Hinglish news lines that matter for Indian markets (policy, global, big corporate news, data releases), facts only.
4. `bullets` "Aaj ka calendar" — events today (expiry day, data releases, results, RBI/Fed events). If nothing scheduled, say so plus one line of context.

## Post-market carousel (4 slides)

1. `cover` — kicker `MARKET KE BAAD`, date title, sub `Aaj market ne kya kiya — aur kyun`, chip `NIFTY +0.42%` (tone by sign).
2. `table` "Index closing" — Nifty 50, Sensex, Bank Nifty, Nifty Midcap 100 (close + % change).
3. `flows` "FII / DII (cash, provisional)" — unit `₹ crore`, net figures with sign; tone up for net buy, down for net sell. Note: "Provisional data, NSE".
4. `bullets` "Market kyun chala?" — 2–3 reasons reported by news sources + "Top sector: X · Weakest: Y" (NSE sectoral indices).

Spec format and an example: `tools/render.py` docstring. Render: `python3 tools/render.py spec.json daily/DATE/pre` — fix any `OVERFLOW` warning by shortening text.

## Caption template (Hinglish)

```
Market se pehle | Tue, 8 Dec 🌅            (or: Market ke baad | Tue, 8 Dec 🌆)
<2 lines: the main cue / why market moved, facts only>

Sources: <short list>

⚠️ Sirf information ke liye, prediction nahi. Hum SEBI-registered advisor nahi hain — koi buy/sell call nahi.

#stockmarketindia #nifty50 #sensex #giftnifty #marketupdate #fiidii #sharemarketindia #candleandcosmos
```
(Pre: swap `#fiidii` for `#premarket`. Post: swap `#giftnifty` for `#marketclosing`.)
