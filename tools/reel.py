#!/usr/bin/env python3
"""Candle & Cosmos reel renderer: spec JSON -> 1080x1920 30fps H.264/AAC mp4 + cover jpg.

Usage: python3 tools/reel.py reels/<id>.json --out out_dir [--stills]

Voice (since 18 Dec 2026): AI4Bharat Indic-TTS Hindi male (spec "engine": "ai4b", the default; set up with sh tools/setup_voice.sh).
Fallback / "engine": "kokoro": Kokoro TTS Hindi male voice hm_psi at speed 0.95, made extra soft with an ffmpeg EQ/de-esser/compressor chain (Aman asked for a soft Indian young male voice). Each scene's `vo` MUST be Devanagari
(Hindi phonemizer); `cap` is the Roman-Hinglish on-screen caption shown word by word.
Scenes without `vo` are silent text beats lasting `dur` seconds (memes).
Setup: pip install --break-system-packages kokoro-onnx soundfile ; put kokoro-v1.0.onnx and
voices-v1.0.bin (github.com/thewh1teagle/kokoro-onnx releases, model-files-v1.0) in $KOKORO_DIR
(default tools/models).

Card types: title, text, list, candle, pair, stat, lesson, table (market rows: {"type":"table","title":"Closing","rows":[{"label":"Nifty 50","value":"25,660.25","change":"-0.03%","tone":"down"}],"note":"NSE / BSE · 17 Dec"}).
Spec:
{ "id": "001-back", "voice": "hm_omega", "speed": 1.0, "keywords": ["roz","tips"],
  "scenes": [
    {"chip": "CANDLE & COSMOS", "vo": "...", "cap": "...", "card": {"type": "title", "lines": ["11 MAHINE", "GAYAB", "AB ROZ"]}},
    {"card": {"type": "text", "text": "...", "sub": "..."}},
    {"card": {"type": "list", "items": ["...", "..."]}},
    {"card": {"type": "candle", "kind": "doji|hammer|star|green|red", "label": "DOJI"}},
    {"card": {"type": "pair", "left": {"kind": "hammer", "label": "HAMMER"}, "right": {"kind": "star", "label": "SHOOTING STAR"}}},
    {"card": {"type": "stat", "value": "Rs 1,000", "label": "max risk per trade"}},
    {"card": {"type": "lesson", "text": "..."}}
  ],
  "caption": "Instagram caption" }
"""
import argparse, json, math, os, re, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = os.environ.get("KOKORO_DIR", os.path.join(HERE, "models"))
W, H, FPS, SR = 1080, 1920, 30, 24000
LEAD = 0.05   # voice starts almost at once: the first second decides whether people keep watching
GAP = 0.06    # between voiced scenes
MAX_PAUSE = 0.04  # longest silence kept INSIDE a phrase (Kokoro holds word-final t/ʈ silent for 0.2-0.4 s)
COMMA_PAUSE, STOP_PAUSE = 0.10, 0.16  # the only real pauses: after a comma / after a full stop
# Hindi letter names that Kokoro reads one by one with full stress ("आर बी आई" -> "R. B. I."): join them into one word.
# (के, ए, ओ, ई are left out because they are also ordinary Hindi words.)
LETTERS = "बी|सी|डी|एफ़|एफ|जी|एच|आई|जे|एल|एम|एन|पी|क्यू|आर|एस|टी|यू|वी|डब्ल्यू|एक्स|वाई|ज़ेड"
ACRO = re.compile(rf"(?<!\S)((?:{LETTERS})(?:\s+(?:{LETTERS}))+)(?!\S)")

def hindi_phonemes(k, text):
    """Kokoro/espeak Hindi phonemes with two fixes: ड़/ढ़ come out as 'r.'/'r.h' and Kokoro reads that '.' as a
    full stop (a pause and a falling tone in the middle of बड़ा, चढ़ा, बढ़कर...), and spaced acronyms are joined."""
    text = ACRO.sub(lambda m: re.sub(r"\s+", "", m.group(1)), text)
    p = k.tokenizer.phonemize(text, "hi")
    p = re.sub(r"r\.h", "ɽh", p); p = re.sub(r"r\.", "ɽ", p)
    p = p.replace(".", "").strip()
    # espeak gives every Hindi word full stress, so Kokoro reads word by word; keep one full stress per phrase
    i = p.find("ˈ")
    return p if i < 0 else p[:i + 1] + p[i + 1:].replace("ˈ", "ˌ")

def say(k, text, voice, speed):
    """Voice a Devanagari line phrase by phrase: no pauses inside a phrase, short ones only at , and । . ? !"""
    parts = [x for x in re.split(r"([,،;:।.?!—]+)", text)]
    out = []
    for j in range(0, len(parts), 2):
        phrase = parts[j].strip(); punct = parts[j + 1] if j + 1 < len(parts) else ""
        if not phrase: continue
        a, _ = k.create(hindi_phonemes(k, phrase), voice=voice, speed=speed, lang="hi", is_phonemes=True)
        a = tighten(a / max(1e-6, np.abs(a).max()) * 0.85, SR, thr=0.02)
        out.append(a)
        out.append(np.zeros(int(SR * (COMMA_PAUSE if any(c in punct for c in ",،;:—") else STOP_PAUSE))))
    return np.concatenate(out[:-1]) if out else np.zeros(1)

AI4B_DIR = os.environ.get("AI4B_DIR", os.path.join(MODELS, "ai4b", "hi"))
_AI4B = None

def ai4b_engine():
    """AI4Bharat Indic-TTS Hindi FastPitch + HiFi-GAN (Coqui TTS). Aman chose its male voice on 18 Dec 2026.
    Setup: sh tools/setup_voice.sh. Returns None if it is not installed (then Kokoro is used)."""
    global _AI4B
    if _AI4B is None:
        try:
            import warnings; warnings.filterwarnings("ignore")
            from TTS.utils.synthesizer import Synthesizer
            import contextlib, io
            with contextlib.redirect_stdout(io.StringIO()):
                _AI4B = Synthesizer(tts_checkpoint=f"{AI4B_DIR}/fastpitch/best_model.pth", tts_config_path=f"{AI4B_DIR}/fastpitch/config.json",
                                    tts_speakers_file=f"{AI4B_DIR}/fastpitch/speakers.pth", vocoder_checkpoint=f"{AI4B_DIR}/hifigan/best_model.pth",
                                    vocoder_config=f"{AI4B_DIR}/hifigan/config.json", use_cuda=False)
        except Exception as ex:
            print("AI4Bharat voice not available, falling back to Kokoro:", str(ex)[:200]); _AI4B = False
    return _AI4B or None

def say_ai4b(syn, text, speaker="male"):
    """Same phrase-by-phrase rules as say(): no pauses inside a phrase, short ones at , and । . ? !"""
    import contextlib, io
    text = ACRO.sub(lambda m: re.sub(r"\s+", "", m.group(1)), text)
    text = text.replace('"', "").replace("“", "").replace("”", "")
    if re.search(r"[0-9A-Za-z%₹]", text):
        print("WARNING: vo has digits/latin/%/₹ that the AI4Bharat voice skips; write them in Devanagari words:", text)
    parts = re.split(r"([,،;:।.?!—]+)", text); out = []
    for j in range(0, len(parts), 2):
        phrase = parts[j].strip(); punct = parts[j + 1] if j + 1 < len(parts) else ""
        if not phrase: continue
        with contextlib.redirect_stdout(io.StringIO()):
            wav = np.array(syn.tts(phrase + ("?" if "?" in punct else "."), speaker_name=speaker), dtype=np.float64)
        sr0 = syn.output_sample_rate
        if sr0 != SR:  # resample to the reel's sample rate
            wav = np.interp(np.arange(0, len(wav), sr0 / SR), np.arange(len(wav)), wav)
        out.append(tighten(wav / max(1e-6, np.abs(wav).max()) * 0.85, SR, max_pause=0.08, thr=0.02))
        out.append(np.zeros(int(SR * (COMMA_PAUSE if any(c in punct for c in ",،;:—") else STOP_PAUSE))))
    return np.concatenate(out[:-1]) if out else np.zeros(1)

def tighten(a, sr, max_pause=MAX_PAUSE, pad=0.02, thr=0.03):
    """Cut every silence longer than max_pause down to max_pause and trim both ends, so the voice never stalls."""
    w = int(sr * 0.01); n = len(a) // w
    if n == 0: return a
    e = np.sqrt((a[:n * w].reshape(n, w) ** 2).mean(1))
    loud = e >= np.abs(a).max() * thr
    if not loud.any(): return a
    first, last = np.argmax(loud), n - 1 - np.argmax(loud[::-1])
    keep = int(max_pause / 0.01); padw = max(1, int(pad / 0.01))
    out, j = [], first
    while j <= last:
        if loud[j]:
            out.append(a[j * w:(j + 1) * w]); j += 1; continue
        k = j
        while k <= last and not loud[k]: k += 1
        run = k - j
        if run <= keep: out.append(a[j * w:k * w])
        else:  # keep a little tail of the previous word and lead-in of the next one, drop the middle
            h = keep // 2; out.append(a[j * w:(j + h) * w]); out.append(a[(k - (keep - h)) * w:k * w])
        j = k
    lead = a[max(0, (first - padw) * w):first * w]; tail = a[(last + 1) * w:(last + 1 + padw) * w]
    return np.concatenate([lead] + out + [tail])
BG = (11, 16, 32); INK = (242, 244, 248); MUTED = (169, 179, 199); ACC = (108, 184, 255)
GRN = (52, 211, 153); RED = (248, 113, 113); CARD = (20, 27, 51); EDGE = (44, 58, 96)

def font(w, size):
    names = {"black": "Inter-Black.otf", "bold": "Inter-Bold.otf", "semi": "Inter-SemiBold.otf", "med": "Inter-Medium.otf"}
    for d in ("/usr/share/fonts/opentype/inter/", "/usr/share/fonts/truetype/inter/"):
        p = d + names[w]
        if os.path.exists(p): return ImageFont.truetype(p, size)
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size)

def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def tw(f, s): return f.getlength(s)
def wrap(words, f, maxw):
    lines, cur = [], []
    for w in words:
        if cur and tw(f, " ".join(cur + [w])) > maxw: lines.append(cur); cur = [w]
        else: cur.append(w)
    if cur: lines.append(cur)
    return lines
def rr(img, box, r, fill, outline=None, width=0, alpha=255):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).rounded_rectangle(box, r, fill=(fill + (alpha,)) if fill else None,
                                            outline=(outline + (alpha,)) if outline else None, width=width)
    img.alpha_composite(layer)

def music(seconds, quiet):
    """Soft original lo-fi pad (Am-F-C-G) with a gentle pulse. No third-party audio."""
    t = np.arange(int(seconds * SR)) / SR
    chords = [[220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [196.0, 261.63, 329.63], [196.0, 246.94, 293.66]]
    out = np.zeros_like(t)
    seg = 2.4
    for i, c in enumerate(chords * int(seconds // (seg * 4) + 2)):
        s, e = i * seg, (i + 1) * seg
        m = (t >= s) & (t < e + 0.4)
        if not m.any(): break
        tt = t[m] - s
        env = np.minimum(1, tt / 0.35) * np.exp(-np.maximum(0, tt - seg) * 6)
        for f in c:
            out[m] += env * (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * f * 2 * tt)) / 6
    beat = 60 / 84
    for k in range(int(seconds / beat) + 1):
        s = int(k * beat * SR); n = int(0.12 * SR)
        if s + n < len(out):
            kk = np.arange(n) / SR
            out[s:s + n] += 0.35 * np.sin(2 * np.pi * (90 - 300 * kk) * kk) * np.exp(-kk * 30)
    out /= max(1e-6, np.abs(out).max())
    return out * (0.07 if quiet else 0.30)

class Reel:
    def __init__(self, spec, wd):
        self.s = spec; self.wd = wd; os.makedirs(wd, exist_ok=True)
        self.key = {k.lower() for k in spec.get("keywords", [])}
        y, x = np.mgrid[0:H, 0:W]
        d = np.clip(np.sqrt(((x - W / 2) / W) ** 2 + ((y - H * 0.4) / H) ** 2) / 0.8, 0, 1)[..., None]
        bg = (np.array((22, 32, 64)) * (1 - d) + np.array(BG) * d).astype(np.uint8)
        self.bg = Image.fromarray(bg, "RGB").convert("RGBA")
        dr = ImageDraw.Draw(self.bg); rng = np.random.default_rng(7)
        for _ in range(70):
            sx, sy, r = rng.integers(0, W), rng.integers(0, H), rng.choice([1, 1, 2])
            dr.ellipse((sx - r, sy - r, sx + r, sy + r), fill=(255, 255, 255, int(rng.integers(60, 160))))

    def voice(self):
        sc = self.s["scenes"]; self.lens = []
        k = None
        for i, s in enumerate(sc):
            if s.get("vo"):
                eng = self.s.get("engine", "ai4b")
                syn = ai4b_engine() if eng == "ai4b" else None
                if syn is not None:
                    a = say_ai4b(syn, s["vo"], self.s.get("ai4b_speaker", "male")); self.engine = "ai4b"
                else:
                    if k is None:
                        from kokoro_onnx import Kokoro
                        k = Kokoro(os.path.join(MODELS, "kokoro-v1.0.onnx"), os.path.join(MODELS, "voices-v1.0.bin"))
                    a = say(k, s["vo"], self.s.get("voice", "hm_psi"), self.s.get("speed", 0.95)); self.engine = "kokoro"
                sr = SR
                import soundfile as sf
                raw = os.path.join(self.wd, f"raw{i}.wav"); sf.write(raw, a, sr)
                # soft, warm voice: gentle high-cut, mild compression, warmth at 200 Hz, less bite at 3.5 kHz
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af",
                                "lowpass=f=6000,highpass=f=90,deesser=i=0.6,acompressor=threshold=-20dB:ratio=3:attack=8:release=150,"
                                "equalizer=f=180:t=q:w=1:g=2.5,equalizer=f=3000:t=q:w=1.2:g=-3,equalizer=f=5000:t=q:w=1:g=-3,volume=0.85",
                                "-ar", str(SR), "-ac", "1", os.path.join(self.wd, f"vo{i}.wav")], check=True)
                vo = os.path.join(self.wd, f"vo{i}.wav"); b, _ = sf.read(vo)
                b = tighten(b, SR, max_pause=STOP_PAUSE + 0.02); sf.write(vo, b, SR)  # only trims the ends now
                self.lens.append(len(b) / SR)
            else:
                self.lens.append(float(s.get("dur", 2.2)))
        n = len(sc)
        # voiced scenes run back to back (no dead air between sentences); silent meme beats keep their own timing
        self.durs = [L + (LEAD + (1.6 if i == n - 1 else (GAP if sc[i].get("vo") else 0.35))) for i, L in enumerate(self.lens)]
        self.starts = np.cumsum([0] + self.durs[:-1]).tolist()
        self.total = sum(self.durs)
        self.chunks = []
        for i, s in enumerate(sc):
            words = (s.get("cap") or "").split(); out, cur = [], []
            for w in words:
                cur.append(w)
                if len(cur) >= 3 or w.endswith((".", ",", "?", ":", "!", "—")): out.append(cur); cur = []
            if cur: out.append(cur)
            tot = sum(len(" ".join(c)) for c in out) or 1; t = LEAD; res = []
            for c in out:
                dd = self.lens[i] * len(" ".join(c)) / tot; res.append((t, t + dd, c)); t += dd
            self.chunks.append(res)

    # ---- drawing ----
    def chip(self, img, text):
        f = font("bold", 32); w = tw(f, text) + 64; x0 = (W - w) / 2
        rr(img, (x0, 210, x0 + w, 280), 35, BG, outline=ACC, width=3)
        ImageDraw.Draw(img).text((W / 2, 245), text, font=f, fill=ACC, anchor="mm")

    def brand(self, img):
        d = ImageDraw.Draw(img); f = font("bold", 30)
        d.ellipse((W / 2 - tw(f, "CANDLE & COSMOS") / 2 - 34, 118, W / 2 - tw(f, "CANDLE & COSMOS") / 2 - 18, 134), fill=ACC)
        d.text((W / 2 + 8, 126), "CANDLE & COSMOS", font=f, fill=MUTED, anchor="mm")

    BOX = (80, 380, 1000, 1180)

    def card_title(self, img, c, t, L):
        d = ImageDraw.Draw(img); p = ease(t / 0.3); lines = c["lines"]
        cols = c.get("colors") or [INK] + [ACC] * (len(lines) - 1)
        y = 780 - 85 * len(lines)
        for j, txt in enumerate(lines):
            size = 150 if len(lines) <= 3 else 120
            f0 = font("black", size); size = min(size, int(size * 920 / max(1, tw(f0, txt))))
            f = font("black", int(size * (0.86 + 0.14 * p)))
            col = cols[j] if isinstance(cols[j], tuple) else tuple(cols[j])
            d.text((W / 2, y + j * 170), txt, font=f, fill=col, anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))

    def card_text(self, img, c, t, L):
        a = ease(t / 0.3); rr(img, self.BOX, 36, CARD, outline=EDGE, width=3, alpha=int(255 * a))
        d = ImageDraw.Draw(img); f = font("black", 72)
        lines = wrap(c["text"].split(), f, 800)
        while len(lines) > 6: f = font("black", f.size - 4); lines = wrap(c["text"].split(), f, 800)
        lh = int(f.size * 1.2); y = 760 - lh * len(lines) / 2
        for ln in lines:
            d.text((W / 2, y + lh / 2), " ".join(ln), font=f, fill=INK, anchor="mm"); y += lh
        if c.get("sub"): d.text((W / 2, 1110), c["sub"], font=font("bold", 38), fill=ACC, anchor="mm")

    def card_list(self, img, c, t, L):
        rr(img, self.BOX, 36, CARD, outline=EDGE, width=3)
        d = ImageDraw.Draw(img); items = c["items"]; f = font("bold", 52)
        if c.get("title"): d.text((130, 430), c["title"], font=font("black", 56), fill=ACC)
        y = 540 if c.get("title") else 450; step = max(0.5, L * 0.85 / max(1, len(items)))
        for i, it in enumerate(items):
            at = 0.1 + i * step
            if t < at: break
            p = ease((t - at) / 0.25); lines = wrap(it.split(), f, 740)
            x = 130 + (1 - p) * 40
            d.ellipse((x, y + 20, x + 20, y + 40), fill=ACC)
            for ln in lines:
                d.text((x + 44, y), " ".join(ln), font=f, fill=INK + (int(255 * p),)); y += 66
            y += 30

    def card_table(self, img, c, t, L):
        """Market table: rows [{label, value, change, tone up|down|flat}], optional title and note. Rows slide in one by one."""
        rr(img, self.BOX, 36, CARD, outline=EDGE, width=3)
        d = ImageDraw.Draw(img); rows = c["rows"]
        if c.get("title"): d.text((130, 425), c["title"], font=font("black", 56), fill=ACC)
        size = 50 if len(rows) <= 4 else 44
        while size > 30:
            fl, fv, fc = font("bold", size), font("semi", size), font("black", size)
            wl = max(tw(fl, r["label"]) for r in rows); wv = max(tw(fv, r.get("value", "")) for r in rows); wc = max(tw(fc, r.get("change", "")) for r in rows)
            if 130 + wl + 40 + wv + 40 + wc <= 950: break
            size -= 2
        x_val_r = 950 - wc - 40
        y0 = 540 if c.get("title") else 450
        step_y = min(120, int((1090 - y0) / max(1, len(rows))))
        step_t = max(0.25, L * 0.6 / max(1, len(rows)))
        for i, r in enumerate(rows):
            at = 0.05 + i * step_t
            if t < at: break
            p = ease((t - at) / 0.2); a = int(255 * p); y = y0 + i * step_y + (1 - p) * 20
            col = {"up": GRN, "down": RED}.get(r.get("tone"), MUTED)
            d.text((130, y), r["label"], font=fl, fill=INK + (a,))
            v = r.get("value", "")
            if v: d.text((x_val_r - tw(fv, v), y), v, font=fv, fill=MUTED + (a,))
            ch = r.get("change", "")
            if ch: d.text((950 - tw(fc, ch), y), ch, font=fc, fill=col + (a,))
            if i < len(rows) - 1: d.line((130, y + step_y - 22, 950, y + step_y - 22), fill=EDGE, width=2)
        if c.get("note"): d.text((W / 2, 1140), c["note"], font=font("med", 30), fill=MUTED, anchor="mm")

    def candle(self, d, cx, kind, scale=1.0, label=None):
        top, bot = 470, 1010
        spec = {"doji": (0.47, 0.50, 0.10, 0.90, MUTED), "hammer": (0.18, 0.34, 0.12, 0.95, GRN),
                "star": (0.66, 0.82, 0.05, 0.88, RED), "green": (0.25, 0.75, 0.12, 0.88, GRN), "red": (0.25, 0.75, 0.12, 0.88, RED)}[kind]
        b0, b1, w0, w1, col = spec
        # coordinates measured from top: w0 = top of wick, w1 = bottom of wick
        if kind == "hammer": b0, b1, w0, w1 = 0.16, 0.34, 0.12, 0.95
        if kind == "star": b0, b1, w0, w1 = 0.70, 0.86, 0.08, 0.90
        Y = lambda v: top + (bot - top) * v
        bw = 150 * scale
        d.line((cx, Y(w0), cx, Y(w1)), fill=col, width=int(12 * scale))
        d.rounded_rectangle((cx - bw / 2, Y(b0), cx + bw / 2, max(Y(b1), Y(b0) + 14)), 10, fill=col)
        if label: d.text((cx, 1080), label, font=font("black", int(54 * scale) if scale < 1 else 60), fill=INK, anchor="mm")

    def card_candle(self, img, c, t, L):
        rr(img, self.BOX, 36, CARD, outline=EDGE, width=3)
        p = ease(t / 0.5); layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        self.candle(ImageDraw.Draw(layer), W / 2, c["kind"], 1.0, c.get("label"))
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * p))); img.alpha_composite(layer)

    def card_pair(self, img, c, t, L):
        rr(img, self.BOX, 36, CARD, outline=EDGE, width=3)
        d = ImageDraw.Draw(img)
        self.candle(d, 320, c["left"]["kind"], 0.8, c["left"].get("label"))
        if t > L * 0.4: self.candle(d, 760, c["right"]["kind"], 0.8, c["right"].get("label"))

    def card_stat(self, img, c, t, L):
        rr(img, self.BOX, 36, CARD, outline=EDGE, width=3)
        d = ImageDraw.Draw(img); f = font("black", 150); v = c["value"]
        while tw(f, v) > 840: f = font("black", f.size - 6)
        col = {"up": GRN, "down": RED}.get(c.get("tone"), ACC)
        d.text((W / 2, 720), v, font=f, fill=col, anchor="mm")
        f2 = font("bold", 46)
        for k, ln in enumerate(wrap(c.get("label", "").split(), f2, 800)):
            d.text((W / 2, 860 + k * 60), " ".join(ln), font=f2, fill=MUTED, anchor="mm")

    def card_lesson(self, img, c, t, L):
        a = ease(t / 0.3); rr(img, self.BOX, 36, ACC, alpha=int(255 * a))
        d = ImageDraw.Draw(img); f = font("black", 74); lines = wrap(c["text"].split(), f, 800)
        while len(lines) > 6: f = font("black", f.size - 4); lines = wrap(c["text"].split(), f, 800)
        lh = int(f.size * 1.2); y = 780 - lh * len(lines) / 2
        for ln in lines:
            d.text((W / 2, y + lh / 2), " ".join(ln), font=f, fill=BG, anchor="mm"); y += lh

    def caps(self, img, i, t):
        for a, b, words in self.chunks[i]:
            if a <= t < b + 0.05:
                pop = ease((t - a) / 0.12); f = font("black", int(70 * (0.9 + 0.1 * pop)))
                d = ImageDraw.Draw(img); lines = wrap(words, f, 960); y = 1400 - 44 * len(lines)
                for ln in lines:
                    x = (W - tw(f, " ".join(ln))) / 2
                    for w in ln:
                        col = ACC if w.strip(".,?:!'\"—").lower() in self.key else INK
                        d.text((x, y), w, font=f, fill=col, stroke_width=8, stroke_fill=(0, 0, 0)); x += tw(f, w + " ")
                    y += 88
                break

    def frame(self, i, t):
        sc = self.s["scenes"][i]; L = self.lens[i]; img = self.bg.copy(); self.brand(img)
        if sc.get("chip"): self.chip(img, sc["chip"])
        card = sc.get("card", {"type": "text", "text": ""})
        getattr(self, "card_" + card["type"])(img, card, t, L)
        self.caps(img, i, t)
        if i == len(self.s["scenes"]) - 1 and t > LEAD + L + 0.15:
            p = ease((t - LEAD - L - 0.15) / 0.3); f = font("black", 52)
            txt = "FOLLOW · @candleandcosmos"; w = tw(f, txt) + 90; x0 = (W - w) / 2
            rr(img, (x0, 1520, x0 + w, 1630), 55, BG, outline=ACC, width=5, alpha=int(255 * p))
            ImageDraw.Draw(img).text((W / 2, 1575), txt, font=f, fill=ACC + (int(255 * p),), anchor="mm")
        d = ImageDraw.Draw(img)
        d.text((W / 2, 1800), "Education only · Not SEBI-registered advice · No buy/sell calls", font=font("med", 28), fill=MUTED, anchor="mm")
        return img.convert("RGB")

    def render(self, out, stills=False):
        self.voice(); os.makedirs(out, exist_ok=True); rid = self.s["id"]
        if stills:
            for i in range(len(self.s["scenes"])):
                self.frame(i, LEAD + self.lens[i] * 0.8).save(os.path.join(out, f"{rid}_s{i}.png"))
            return
        # audio
        total_n = int(self.total * SR) + SR
        mix = np.zeros(total_n); any_vo = False
        import soundfile as sf
        for i, s in enumerate(self.s["scenes"]):
            p = os.path.join(self.wd, f"vo{i}.wav")
            if s.get("vo") and os.path.exists(p):
                a, _ = sf.read(p); st = int((self.starts[i] + LEAD) * SR); mix[st:st + len(a)] += a; any_vo = True
        bgm = music(self.total + 1, quiet=any_vo)[:total_n]; mix[:len(bgm)] += bgm
        mix = mix / max(1e-6, np.abs(mix).max()) * 0.9
        wav = os.path.join(self.wd, "mix.wav"); sf.write(wav, np.stack([mix, mix], 1), SR)
        mp4 = os.path.join(out, f"{rid}.mp4")
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
               "-i", wav, "-c:v", "libx264", "-profile:v", "main", "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "24",
               "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-shortest", "-movflags", "+faststart", mp4]
        pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        nfr = int(self.total * FPS); cover = None
        for fi in range(nfr):
            tt = fi / FPS; i = max(k for k, s0 in enumerate(self.starts) if s0 <= tt)
            fr = self.frame(i, tt - self.starts[i])
            if cover is None and i == 0 and tt - self.starts[0] > 0.6: cover = fr
            pr.stdin.write(fr.tobytes())
        pr.stdin.close(); pr.wait()
        (cover or fr).save(os.path.join(out, f"{rid}.jpg"), quality=90)
        print(mp4, f"{self.total:.1f}s", f"{os.path.getsize(mp4)/1e6:.2f}MB", "voice:", getattr(self, "engine", "none (silent)"))

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("spec"); ap.add_argument("--out", default="out"); ap.add_argument("--stills", action="store_true")
    a = ap.parse_args(); spec = json.load(open(a.spec))
    Reel(spec, os.path.join("/tmp/reelwork", spec["id"])).render(a.out, a.stills)
