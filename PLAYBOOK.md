# Daily market posts — playbook

Two extra weekday posts for Instagram @candleandcosmos, on top of the planned 12:30 PM post and 7:30 PM reel.

**Language: all carousel posts (slides and captions) are in English.** Only reels use Hinglish.

| Post | Goes out | Task runs | Folder |
|---|---|---|---|
| Before the Bell (pre-market) | 8:30 AM IST | ~7:40 AM IST | `daily/YYYY-MM-DD/pre/` |
| After the Bell (post-market) | 6:00 PM IST (later if FII/DII data is late) | ~5:35 PM IST | `daily/YYYY-MM-DD/post/` |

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

1. `cover` — kicker `BEFORE THE BELL`, title `Tue, 8 Dec` style, sub `Global cues + today's news`, mood chip (tone up/flat/down).
2. `table` "Global cues" — GIFT Nifty (level + % vs previous Nifty close), Dow Jones, Nasdaq (overnight close %), Nikkei 225 (live/opening %), Brent crude ($ + %), USD/INR. Note: sources + time checked.
3. `bullets` "Today's news" — 3 short English news lines that matter for Indian markets (policy, global, big corporate news, data releases), facts only.
4. `bullets` "On the calendar today" — events today (expiry day, data releases, results, RBI/Fed events). If nothing scheduled, say so plus one line of context.

## Post-market carousel (4 slides)

1. `cover` — kicker `AFTER THE BELL`, date title, sub `What the market did today — and why`, chip `NIFTY +0.42%` (tone by sign).
2. `table` "Index closing" — Nifty 50, Sensex, Bank Nifty, Nifty Midcap 100 (close + % change).
3. `flows` "FII / DII (cash, provisional)" — unit `₹ crore`, net figures with sign; tone up for net buy, down for net sell. Note: "Provisional data, NSE".
4. `bullets` "Why the market moved" — 2–3 reasons reported by news sources + "Top sector: X · Weakest: Y" (NSE sectoral indices).

Spec format and an example: `tools/render.py` docstring. Render: `python3 tools/render.py spec.json daily/DATE/pre` — fix any `OVERFLOW` warning by shortening text.

## Caption template (English)

```
Before the Bell | Tue, 8 Dec 🌅            (or: After the Bell | Tue, 8 Dec 🌆)
<2 lines: the main cues / why the market moved, facts only>

Sources: <short list>

⚠️ For information only, not a prediction. We are not SEBI-registered advisors — no buy/sell calls.

#stockmarketindia #nifty50 #sensex #premarket #candleandcosmos
```
(Post: swap `#premarket` for `#marketclosing`.) **Max 5 hashtags** — Instagram's limit since Dec 2025.

## Reach rules (all planned and daily content)

Why: our first 10 days (8–17 Dec) — carousels reached only 5–10 accounts (followers only), reels ~100, and viewers left reels after 2–6 s on 30–60 s videos. The one same-night news reel (Fed hike, 10 Dec) reached 1,214. Instagram ranks reels mainly on watch time and **sends per reach** (the top signal for reaching non-followers), then likes per reach; it ranks caption keywords and on-screen text over hashtags.

Reels:
- **15–30 s (35 s max), 3–5 scenes, one idea.** Each `vo` is 1–2 short sentences.
- **Hook at second 0**, on screen and spoken at once: a curiosity gap, a surprising (true) number, a common mistake, or a POV. Never open with the brand name or a generic title ("Candlestick basics").
- **No dead air.** `tools/reel.py` caps every pause in the voice at 0.09 s and runs voiced scenes back to back. Don't add scenes that only repeat the previous one.
- **End with a send CTA** ("Ye reel us dost ko bhejo jo…") most weeks; rotate with a comment CTA. Sends > saves > comments > follows.
- **No emoji in reel card text** (the font has none; they render as boxes). Emoji go in captions only.
- **Timely beats evergreen:** when a big event lands (Fed/RBI decision, Budget, a big market fall), make a 20–30 s explainer reel the same day.
- Memes: relatable trader moments, 4–5 beats, 12–20 s.

Captions (posts and reels):
- **Line 1 = the searchable phrase people type**, e.g. "RBI MPC minutes explained in Hindi", "Hammer candlestick pattern in Hindi". Hook on line 2.
- **Max 5 hashtags:** 3–4 specific topic tags + `#candleandcosmos`. No generic tags (#viral, #reels, #explore).
- One CTA, preferring send/share.

Carousels:
- **7–10 slides** for education carousels; cover = an 8–10 word promise or curiosity line; slide 2 must make sense alone (Instagram re-shows unswiped carousels from slide 2).
- Pair each education carousel with a reel on the same topic when possible.

## Weekly content (planned posts + reels) — approve-only flow

Aman only replies **"approve"**. Everything else is automated.

- `content/plan.json` is the content calendar (one entry per day: `post` = English carousel, `reel` = Hinglish reel script). When it runs out (after 6 Jan 2027), extend it with new days that follow the same weekly rhythm and rules, without repeating topics.
- Carousels: `python3 tools/post.py content/plan.json YYYY-MM-DD weekN/` (week-1 visual style). Slide text English.
- Reels: write `reels/YYYY-MM-DD-slug.json` (see `tools/reel.py` docstring and existing specs), then `KOKORO_DIR=... python3 tools/reel.py reels/<id>.json --out reels/weekN`. Voice: `hm_psi`, speed 0.95 (extra-soft young male; Aman approved). `vo` in Devanagari Hindi, `cap` in Roman Hinglish. Memes: no `vo`, text beats with `dur`. Voiced reels get `isAiGenerated: true` in Buffer.
- Weekly recap (Saturday post + reel): real Nifty/Sensex/sector/news numbers for the week, two-source rule, no [FILL] left.
- Every planned item goes to Buffer as a **draft** with media, caption and its planned `dueAt` (posts 12:30, reels 19:30 IST).
- Approval = Buffer tag **`cc-approved`** (id `6b17990b94f7f1d40f72ccad`). The weekly build asks Aman; when he replies "approve" in that run, tag every draft of that batch. If he names items to drop/change, fix those first.
- Nightly top-up schedules only `cc-approved` drafts, in dueAt order, keeping at most **8** scheduled posts on the channel (2 slots stay free for the daily 8:30 AM / 6 PM posts).
- Never schedule the draft "Candle & Cosmos is back" reel (8 Dec) — Aman rejected it.
- Push media with `git -c push.negotiate=true push`; if a raw URL 404s right after pushing (CDN cache), use the commit-SHA raw URL instead of `main`.
