# Daily market reels — playbook

Two extra weekday **reels** for Instagram @candleandcosmos, on top of the planned 12:30 PM post and 7:30 PM reel. Since 18 Dec 2026 (Aman's decision) Before the Bell and After the Bell go out as **Hinglish reels, not carousels**: carousels reached only 5–10 accounts.

**Language:** reels use Devanagari `vo` + Roman Hinglish `cap`. **Voice: AI4Bharat Hindi male** (Aman's choice, 18 Dec 2026; `tools/reel.py` default `"engine": "ai4b"`), set up with `sh tools/setup_voice.sh`; Kokoro `hm_psi` is only the automatic fallback. Aman (18 Dec 2026): keep this voice until reach improves; then revisit, e.g. Sarvam's Manan voice, since the AI4Bharat model's licence for commercial use is unclear. Numbers and index names on cards stay in digits/English. Planned weekly carousels stay English.

| Reel | Goes out | Task runs | Folder |
|---|---|---|---|
| Before the Bell (pre-market) | 8:30 AM IST | ~7:40 AM IST | `daily/YYYY-MM-DD/pre/` |
| After the Bell (post-market) | 6:00 PM IST (later if FII/DII data is late; never between 19:15 and 19:45, the planned reel's slot) | ~7:20 PM IST | `daily/YYYY-MM-DD/post/` |

Skip Saturdays, Sundays and NSE trading holidays (check NSE's holiday list for the current year; 25 Dec 2026 is a holiday).

## Buffer

- Organization: "My organization" (`6b16c0d489210b1717909464`)
- Channel: Instagram `candleandcosmos` (`6b16f6455ead0a865d48da7e`) — never post to `debugdaisy`
- Video: `https://raw.githubusercontent.com/imamanpatel/candleandcosmos-media/<commit-sha>/daily/YYYY-MM-DD/<pre|post>/reel.mp4` (use the commit-SHA URL: `main` can serve a cached file right after a push)
- `metadata.instagram`: `{"type": "reel", "shouldShareToFeed": true, "isAiGenerated": true}`, `schedulingType: automatic`, `mode: customScheduled`, `dueAt` in `+05:30`; asset `{video: {id, metadata: {thumbnailOffset: 500}}}` after `upload_asset` with the raw URL
- Free plan: max 10 scheduled posts on the channel at once. If full, save as draft and say so.

## Number rule (non-negotiable)

Every number on a card, in the caption or in the voice must match in **two independent sources** (e.g. NSE/BSE/NSE IX official pages, Moneycontrol, Economic Times, Business Standard, Reuters, CNBC-TV18, Investing.com). Rounding to the shown precision is fine.

- All numbers agree → schedule the reel.
- Any number missing or the sources disagree → render anyway, save the Buffer reel **as a draft**, and push-notify Aman with which number is unconfirmed. Never guess or estimate a figure.

## SEBI rules (non-negotiable)

- Report facts only. No "Nifty will rise/fall", no targets, support/resistance levels, entry/exit, or stocks "to watch/buy/sell".
- Pre-market "mood" is only a summary of the cues already shown: "Mood: positive cues" / "mixed cues" / "weak cues". Never a forecast. The reel says "Sanket hain, prediction nahi" (pre) or "Khabar hai, prediction nahi" (post).
- No individual stock call. Naming a company only when it is the news itself (e.g. results announced), stated as news.

## Reel format (both): 20–30 s, 4–5 scenes, no dead air

Write `daily/YYYY-MM-DD/<pre|post>/reel.json` (spec format: `tools/reel.py` docstring) and render:
`python3 tools/reel.py daily/DATE/pre/reel.json --out /tmp/stills --stills` → look at every still (Read) and fix anything cut off or overlapping → `python3 tools/reel.py daily/DATE/pre/reel.json --out daily/DATE/pre` → rename `<id>.mp4`/`<id>.jpg` to `reel.mp4`/`reel.jpg` (id = `DATE-pre` / `DATE-post`). Check length 20–30 s (ffprobe) and size under 3.8 MB; shorten `vo` lines if longer. Voice setup: `sh tools/setup_voice.sh` (installs Coqui TTS + PyTorch, downloads the AI4Bharat Hindi model and Kokoro into `tools/models`, git-ignored; ~3–5 min, start it in the background while you research). The render prints `voice: ai4b` — if it prints `voice: kokoro`, the setup failed: fix it and render again.
Worked examples with real data: `tools/example-pre-reel.json`, `tools/example-post-reel.json` — copy their structure.

- Each `vo` is 1–2 short sentences. **No digits, %, ₹ or English letters in `vo`** (the AI4Bharat voice skips them): say numbers in Devanagari words, rounded to what the card shows ("शून्य दशमलव चार प्रतिशत"). Card values in digits.
- Card text: no emoji. Table `label` max ~14 characters.
- Scene 1 is the hook: the day's single most striking verified fact, on a `title` card (3 short lines, `colors` green for up / red for down), chip `BEFORE THE BELL · 18 DEC` or `AFTER THE BELL · 18 DEC`.

### Before the Bell (pre-market)
1. Hook `title` — the biggest overnight cue (e.g. "NASDAQ +4% / GIFT NIFTY / +0.4%").
2. `table` "Global cues" — GIFT Nifty (level + % vs previous Nifty close), Dow, Nasdaq (overnight close %), Nikkei 225 (live/opening %), Brent ($ + %), USD/INR; max 6 rows; `note` = time checked.
3. `list` "Aaj ki khabrein" — 2–3 short news lines that matter for Indian markets.
4. `lesson` — today's events in one line (expiry, data, RBI/Fed, big results; or "no big event today") + mood + "Sanket hain, prediction nahi". VO ends "Shaam 6 baje milte hain."

### After the Bell (post-market)
1. Hook `title` — the day's story in 3 lines (e.g. "NIFTY FLAT / PAR IT -2.1% / KYUN?").
2. `table` "Closing" — Nifty 50, Sensex, Bank Nifty, Midcap 100 (close + % change, tone by sign); `note` "NSE / BSE · <date>".
3. `list` "Kyun hila market" — 2–3 reasons reported by news sources.
4. `table` "Paisa + sectors" — FII (Rs cr), DII (Rs cr) net with sign, "Top: <sector>", "Weakest: <sector>" (NSE sectoral indices); `note` "NSE provisional · <date>".
5. `lesson` — "Khabar hai, prediction nahi" + send CTA ("us dost ko bhejo jo roz poochta hai, aaj market mein kya hua").

## Caption template (reels)

```
Stock market today in Hindi: <pre-market cues | why Nifty moved> | <Fri, 18 Dec> 🌅   (post: 🌆)
<1–2 Hinglish lines: the main cues / why the market moved, facts only>
<send CTA, e.g. "Us dost ko bhejo jo roz poochta hai market ka haal 📤">

Sources: <short list>

⚠️ Sirf jaankari ke liye, prediction nahi. Hum SEBI-registered advisor nahi hain — koi buy/sell call nahi.

#stockmarketindia #nifty50 #sensex #premarket #candleandcosmos
```
(Post: swap `#premarket` for `#marketclosing`.) **Max 5 hashtags** — Instagram's limit since Dec 2025.

The old carousel renderer `tools/render.py` stays for reference; don't use it for the daily posts.

## Reach rules (all planned and daily content)

Why: our first 10 days (8–17 Dec) — carousels reached only 5–10 accounts (followers only), reels ~100, and viewers left reels after 2–6 s on 30–60 s videos. The one same-night news reel (Fed hike, 10 Dec) reached 1,214. Instagram ranks reels mainly on watch time and **sends per reach** (the top signal for reaching non-followers), then likes per reach; it ranks caption keywords and on-screen text over hashtags.

Reels:
- **15–30 s (35 s max), 3–5 scenes, one idea.** Each `vo` is 1–2 short sentences.
- **Hook at second 0**, on screen and spoken at once: a curiosity gap, a surprising (true) number, a common mistake, or a POV. Never open with the brand name or a generic title ("Candlestick basics").
- **No dead air.** `tools/reel.py` voices each phrase separately, keeps silences inside a phrase to 0.04 s, pauses only at commas (0.10 s) and full stops (0.16 s), and runs voiced scenes back to back. It also fixes two Kokoro Hindi bugs: ड़/ढ़ used to break words mid-way, and spaced acronyms were read letter by letter. Still write acronyms joined in `vo` (आरबीआई, एफ़आईआई, एमपीसी) and prefer commas over many short sentences. Don't add scenes that only repeat the previous one.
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
- Reels: write `reels/YYYY-MM-DD-slug.json` (see `tools/reel.py` docstring and existing specs), then `python3 tools/reel.py reels/<id>.json --out reels/weekN` after `sh tools/setup_voice.sh`. Voice: AI4Bharat Hindi male (Aman's choice, 18 Dec 2026; replaced Kokoro `hm_psi`). `vo` in Devanagari Hindi with numbers as words, `cap` in Roman Hinglish. Memes: no `vo`, text beats with `dur`. Voiced reels get `isAiGenerated: true` in Buffer.
- Weekly recap (Saturday post + reel): real Nifty/Sensex/sector/news numbers for the week, two-source rule, no [FILL] left.
- Every planned item goes to Buffer as a **draft** with media, caption and its planned `dueAt` (posts 12:30, reels 19:30 IST).
- Approval = Buffer tag **`cc-approved`** (id `6b17990b94f7f1d40f72ccad`). The weekly build asks Aman; when he replies "approve" in that run, tag every draft of that batch. If he names items to drop/change, fix those first.
- Nightly top-up schedules only `cc-approved` drafts, in dueAt order, keeping at most **8** scheduled posts on the channel (2 slots stay free for the daily 8:30 AM / 6 PM posts).
- Never schedule the draft "Candle & Cosmos is back" reel (8 Dec) — Aman rejected it.
- Push media with `git -c push.negotiate=true push`; if a raw URL 404s right after pushing (CDN cache), use the commit-SHA raw URL instead of `main`.
