"""Monta un Reel 1080x1920 con la Lanterna parlante.

uso: python3 reel.py script.json out.mp4
script.json: {"voice": "paola" | "if_sara" | "im_nicola", "mood": "neutra", "rubrica": "DESTINI ASSURDI",
              "colore": "#B79CFF", "frasi": ["...", "..."]}
"""
import io, json, math, os, random, subprocess, sys, wave
import numpy as np
import cairosvg
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from lantern import lantern_svg, BG  # noqa: E402
import scene  # noqa: E402

FPS = 30
W, H = 1080, 1920
SR = 24000
PAUSA = 0.38
RHUBARB = os.path.join(ROOT, "tools/Rhubarb-Lip-Sync-1.13.0-Linux/rhubarb")
VOICES = os.path.join(ROOT, "voices")
F_BOLD = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
F_MED = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
F_BEBAS = os.path.join(ROOT, "tools/BebasNeue-Regular.ttf")
LOGO = "/mnt/project-files/profilo/foto-profilo-lanterna.jpg"


def _norm(w):
    import re, unicodedata
    w = unicodedata.normalize("NFKD", w.lower())
    return re.sub(r"[^a-z0-9]", "", w)


def align_whisper(a, frasi, t0, t1):
    """Tempi d'inizio di ogni frase dalle parole riconosciute da Whisper (locale)."""
    import difflib
    from faster_whisper import WhisperModel
    wm = WhisperModel("small", device="cpu", compute_type="int8")
    x = np.interp(np.linspace(0, len(a) - 1, int(len(a) * 16000 / SR)), np.arange(len(a)), a).astype(np.float32)
    segs, _ = wm.transcribe(x, language="it", word_timestamps=True)
    words = [(_norm(w.word), w.start, w.end) for sg in segs for w in sg.words if _norm(w.word)]
    r = lambda p, q: difflib.SequenceMatcher(None, p, q).ratio()
    starts, last = [t0], 0
    for f in frasi[1:]:
        k = [_norm(t) for t in f.split()][:2]
        best, bj = -1, None
        for j in range(last + 1, min(len(words), last + 45)):
            sc = r(k[0], words[j][0]) + (r(k[1], words[j + 1][0]) * 0.8 if j + 1 < len(words) else 0)
            if sc > best + 1e-9:
                best, bj = sc, j
        if bj is None:
            bj = min(last + 1, len(words) - 1)
        starts.append(max(words[bj][1] - 0.05, starts[-1] + 0.3)); last = bj
    return starts + [t1]


def align_words(a, frasi):
    """Tempo (inizio, fine) di ogni parola del testo parlato, da Whisper + allineamento di sequenze."""
    import difflib
    from faster_whisper import WhisperModel
    wm = WhisperModel("small", device="cpu", compute_type="int8")
    x = np.interp(np.linspace(0, len(a) - 1, int(len(a) * 16000 / SR)), np.arange(len(a)), a).astype(np.float32)
    segs, _ = wm.transcribe(x, language="it", word_timestamps=True)
    rec = [(_norm(w.word), w.start, w.end) for sg in segs for w in sg.words if _norm(w.word)]
    script = [(i, _norm(w)) for i, f in enumerate(frasi) for w in f.split() if _norm(w)]
    sm = difflib.SequenceMatcher(None, [w for _, w in script], [r[0] for r in rec], autojunk=False)
    T = [None] * len(script)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            T[blk.a + k] = (rec[blk.b + k][1], rec[blk.b + k][2])
    # parole non riconosciute: fuzzy sul vicino non assegnato, poi interpolazione
    j0 = 0
    for k in range(len(script)):
        if T[k] is None:
            lo = next((m for m in range(k - 1, -1, -1) if T[m]), None)
            hi = next((m for m in range(k + 1, len(script)) if T[m]), None)
            t_lo = T[lo][1] if lo is not None else 0.0
            t_hi = T[hi][0] if hi is not None else len(a) / SR
            n_lo = lo if lo is not None else -1
            n_hi = hi if hi is not None else len(script)
            f = (k - n_lo) / (n_hi - n_lo)
            c = t_lo + (t_hi - t_lo) * f
            T[k] = (c, min(t_hi, c + 0.25))
    out = [[] for _ in frasi]
    for (i, _), t in zip(script, T):
        out[i].append(t)
    return out


def tts_file(frasi, path):
    """Audio gia' pronto (es. mp3 dal sito ElevenLabs). Le frasi vengono allineate
    dividendo il parlato in base alla lunghezza del testo e agganciando i confini
    alla pausa piu' vicina."""
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                       capture_output=True, check=True)
    a = np.frombuffer(p.stdout, np.float32).copy()
    a = a / max(1e-6, np.abs(a).max()) * 0.9
    hop = int(0.02 * SR)
    env = np.array([np.sqrt(np.mean(a[i:i + hop] ** 2)) for i in range(0, len(a) - hop, hop)])
    thr = max(env.max() * 0.04, 1e-4)
    voiced = np.where(env > thr)[0]
    t0, t1 = voiced[0] * 0.02, (voiced[-1] + 1) * 0.02
    # pause interne di almeno 0.25 s
    sil, run = [], None
    for i, e in enumerate(env):
        if e <= thr:
            run = i if run is None else run
        elif run is not None:
            if (i - run) * 0.02 >= 0.25 and run * 0.02 > t0:
                sil.append(((run + i) / 2) * 0.02)
            run = None
    global WORDS
    wt = align_words(a, frasi)
    bounds = [max(t0, w[0][0] - 0.05) for w in wt] + [t1]
    WORDS = [[(x + 0.3, y + 0.3) for x, y in w] for w in wt]
    lead = 0.3
    audio = np.concatenate([np.zeros(int(lead * SR), np.float32), a])
    tempi = [(bounds[i] + lead, bounds[i + 1] + lead, frasi[i]) for i in range(len(frasi))]
    return audio, tempi


def tts(frasi, voice):
    """Una frase alla volta, cosi' sappiamo dove inizia e finisce ognuna."""
    if voice.startswith("file:"):
        return tts_file(frasi, voice.split(":", 1)[1])
    segs, tempi, t = [], [], 0.0
    if voice == "paola":
        from piper import PiperVoice
        pv = PiperVoice.load(os.path.join(VOICES, "it_IT-paola-medium.onnx"))
        sr_in = pv.config.sample_rate

        def synth(txt):
            return np.concatenate([c.audio_float_array for c in pv.synthesize(txt)])
    elif voice.startswith("eleven:"):
        # ElevenLabs via API (chiave iniettata dal proxy). voice = "eleven:<voice_id>"
        import urllib.request
        vid = voice.split(":", 1)[1]
        sr_in = SR

        def synth(txt):
            body = json.dumps({"text": txt, "model_id": "eleven_multilingual_v2", "language_code": "it",
                               "voice_settings": {"stability": 0.5, "similarity_boost": 0.75, "style": 0.2}}).encode()
            req = urllib.request.Request(
                f"https://api.elevenlabs.io/v1/text-to-speech/{vid}?output_format=mp3_44100_128",
                data=body, headers={"Content-Type": "application/json"})
            mp3 = urllib.request.urlopen(req, timeout=120).read()
            p = subprocess.run(["ffmpeg", "-v", "error", "-i", "-", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                               input=mp3, capture_output=True, check=True)
            return np.frombuffer(p.stdout, np.float32)
    elif voice.startswith("chatterbox"):
        # Chatterbox Multilingual (MIT). voice = "chatterbox" oppure "chatterbox:/percorso/voce-di-riferimento.wav"
        import torch
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS
        torch.set_num_threads(os.cpu_count() or 4)
        cb = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
        ref = voice.split(":", 1)[1] if ":" in voice else None
        sr_in = cb.sr

        def synth(txt):
            kw = {"audio_prompt_path": ref} if ref else {}
            return cb.generate(txt, language_id="it", **kw).squeeze(0).numpy()
    else:
        from kokoro_onnx import Kokoro
        k = Kokoro(os.path.join(VOICES, "kokoro-v1.0.onnx"), os.path.join(VOICES, "voices-v1.0.bin"))
        sr_in = 24000

        def synth(txt):
            return k.create(txt, voice=voice, speed=1.0, lang="it")[0]
    for f in frasi:
        a = synth(f).astype(np.float32)
        if sr_in != SR:
            x = np.linspace(0, len(a) - 1, int(len(a) * SR / sr_in))
            a = np.interp(x, np.arange(len(a)), a).astype(np.float32)
        tempi.append((t, t + len(a) / SR, f))
        segs += [a, np.zeros(int(PAUSA * SR), np.float32)]
        t += len(a) / SR + PAUSA
    audio = np.concatenate([np.zeros(int(0.3 * SR), np.float32)] + segs)
    tempi = [(a + 0.3, b + 0.3, f) for a, b, f in tempi]
    audio = audio / max(1e-6, np.abs(audio).max()) * 0.9
    return audio, tempi


def write_wav(path, audio):
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((audio * 32767).astype(np.int16).tobytes())


WORDS = None


def chunks_w(frase, a, b, words, max_chars=26):
    """Sottotitoli brevi, ognuno parte quando viene detta la sua prima parola."""
    parole, out, cur, idx, first = frase.split(), [], "", [], None
    for j, p in enumerate(parole):
        if cur and len(cur) + 1 + len(p) > max_chars:
            out.append((cur, first)); cur = p; first = j
        else:
            cur = (cur + " " + p).strip(); first = j if first is None else first
    if cur:
        out.append((cur, first))
    if not words or len(words) != len(parole):
        return chunks(frase, a, b, max_chars)
    st = [max(a, words[f][0] - 0.04) for _, f in out]
    st[0] = a
    res = []
    for i, (c, _) in enumerate(out):
        e = st[i + 1] if i + 1 < len(out) else b
        res.append((st[i], e, c))
    return res


def chunks(frase, a, b, max_chars=26):
    """Divide la frase in sottotitoli brevi, tempi proporzionali alle lettere."""
    parole, out, cur = frase.split(), [], ""
    for p in parole:
        if cur and len(cur) + 1 + len(p) > max_chars:
            out.append(cur); cur = p
        else:
            cur = (cur + " " + p).strip()
    if cur:
        out.append(cur)
    tot = sum(len(c) for c in out)
    res, t = [], a
    for c in out:
        d = (b - a) * len(c) / tot
        res.append((t, t + d, c)); t += d
    return res


_cache = {}


def lantern_layer(mood, mouth, lid, look, glow):
    key = (mood, mouth, lid, look, glow)
    if key not in _cache:
        svg = lantern_svg(mood=mood, mouth=mouth, lid=lid, look=look, glow=glow, bg=False)
        _cache[key] = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode()))).convert("RGBA")
    return _cache[key]


_small = {}


def small(lay, *key):
    if key not in _small:
        _small[key] = lay.resize((497, 883), Image.LANCZOS).transform((W, 883), Image.AFFINE, (1, 0, -291, 0, 1, 0))
    return _small[key]


def base_frame(rubrica, colore):
    im = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(F_BEBAS, 64)
    tw = d.textlength(rubrica, font=f)
    d.text(((W - tw) / 2, 165), rubrica, font=f, fill=colore)
    # logo + handle in basso a sinistra
    logo = Image.open(LOGO).convert("RGB").resize((84, 84))
    m = Image.new("L", (84, 84), 0); ImageDraw.Draw(m).ellipse((0, 0, 83, 83), fill=255)
    im.paste(logo, (60, 1776), m)
    d.text((160, 1798), "@lalanterna.storie", font=ImageFont.truetype(F_MED, 34), fill="#EDE6FF")
    return im


def wrap(d, txt, font, maxw):
    righe, cur = [], ""
    for p in txt.split():
        t = (cur + " " + p).strip()
        if d.textlength(t, font=font) > maxw and cur:
            righe.append(cur); cur = p
        else:
            cur = t
    return righe + [cur]


def copertina(cfg, out_jpg):
    """Copertina 1080x1920 del Reel. Tutto il contenuto sta nella zona centrale 3:4
    (y 240-1680), cosi' la griglia del profilo non lo taglia."""
    mood = cfg.get("mood", "neutra")
    cov = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(cov)
    f = ImageFont.truetype(F_BEBAS, 72)
    r = cfg.get("rubrica", "")
    d.text(((W - d.textlength(r, font=f)) / 2, 285), r, font=f, fill=cfg.get("colore", "#B79CFF"))
    lay = lantern_layer(mood, "X", 0.0, (0.0, 0.0), 0.9)
    k = 0.78
    sm = lay.resize((int(W * k), int(H * k)), Image.LANCZOS)
    cov.alpha_composite(sm, (int((W - sm.width) / 2), 400 - int(320 * k)))
    d = ImageDraw.Draw(cov)
    fb = ImageFont.truetype(F_BEBAS, 150); y = 1330
    for riga in wrap(d, cfg.get("titolo", "").upper(), fb, 960):
        d.text(((W - d.textlength(riga, font=fb)) / 2, y), riga, font=fb, fill="#FFFFFF"); y += 140
    # logo + handle in basso (visibile nella vista 9:16)
    logo = Image.open(LOGO).convert("RGB").resize((84, 84))
    m = Image.new("L", (84, 84), 0); ImageDraw.Draw(m).ellipse((0, 0, 83, 83), fill=255)
    cov.paste(logo, (60, 1776), m)
    d.text((160, 1798), "@lalanterna.storie", font=ImageFont.truetype(F_MED, 34), fill="#EDE6FF")
    cov.convert("RGB").save(out_jpg, quality=92)


def main(cfg_path, out_path):
    cfg = json.load(open(cfg_path))
    mood = cfg.get("mood", "neutra")
    work = out_path + ".work"; os.makedirs(work, exist_ok=True)
    audio, tempi = tts(cfg["frasi"], cfg["voice"])
    LEAD = 0.2 if cfg.get("copertina_primo_frame", True) else 0.0   # Instagram usa il 1o fotogramma come copertina
    if LEAD:
        audio = np.concatenate([np.zeros(int(LEAD * SR), np.float32), audio])
        tempi = [(a + LEAD, b + LEAD, f) for a, b, f in tempi]
        if WORDS: WORDS[:] = [[(x + LEAD, y + LEAD) for x, y in w] for w in WORDS]
    if cfg.get("mostra"):  # testo dei sottotitoli (cifre ecc.), uno per frase
        tempi = [(a, b, m) for (a, b, _), m in zip(tempi, cfg["mostra"])]
    audio = np.concatenate([audio, np.zeros(int(1.2 * SR), np.float32)])
    wav = os.path.join(work, "voce.wav"); write_wav(wav, audio)
    mix = wav
    if cfg.get("musica"):  # base strumentale sotto la voce, abbassata quando parla (ducking)
        mix = os.path.join(work, "mix.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-stream_loop", "-1", "-i", cfg["musica"],
                        "-filter_complex",
                        "[0:a]asplit=2[v][sc];[1:a]volume=%s,aformat=channel_layouts=stereo[m];"
                        "[m][sc]sidechaincompress=threshold=0.02:ratio=6:attack=40:release=500[d];"
                        "[v]aformat=channel_layouts=stereo[vs];[vs][d]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[o]"
                        % cfg.get("volume_musica", 0.35),
                        "-map", "[o]", "-ar", str(SR), mix], check=True)
    vis = os.path.join(work, "visemi.json")
    subprocess.run([RHUBARB, "-r", "phonetic", "-f", "json", "-q", wav, "-o", vis], check=True)
    cues = json.load(open(vis))["mouthCues"]
    subs = [c for k, (a, b, f) in enumerate(tempi) for c in chunks_w(f, a, b, (WORDS[k] if WORDS else None))]
    dur = len(audio) / SR
    n = int(dur * FPS)

    # intensita' della fiamma: volume della voce, smussato, 6 livelli
    hop = SR // FPS
    rms = np.array([np.sqrt(np.mean(audio[i * hop:(i + 1) * hop] ** 2) + 1e-9) for i in range(n)])
    rms = np.convolve(rms / rms.max(), np.ones(4) / 4, mode="same")

    random.seed(7)
    blink, t = {}, 1.5
    while t < dur:
        f0 = int(t * FPS); blink.update({f0: 0.5, f0 + 1: 1.0, f0 + 2: 1.0, f0 + 3: 0.5})
        t += random.uniform(2.5, 5.0)
    looks, t, cur = {}, 0.0, (0.0, 0.0)
    while t < dur:
        looks[int(t * FPS)] = cur
        cur = random.choice([(0.0, 0.0), (0.0, 0.0), (0.4, -0.2), (-0.4, -0.2), (0.3, 0.2), (-0.3, 0.1)])
        t += random.uniform(1.8, 3.5)

    scene_spec = cfg.get("scene") or [None] * len(tempi)
    fonti = cfg.get("fonti_scene") or [None] * len(tempi)
    ffonte = ImageFont.truetype(F_MED, 27)
    base = base_frame(cfg.get("rubrica", ""), cfg.get("colore", "#B79CFF"))
    fsub = ImageFont.truetype(F_BOLD, 60)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", mix,
                           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-movflags", "+faststart",
                           "-shortest", out_path], stdin=subprocess.PIPE)
    ci, look = 0, (0.0, 0.0)
    cover_jpg = os.path.join(work, "cover.jpg"); copertina(cfg, cover_jpg)
    cover_bytes = Image.open(cover_jpg).convert("RGB").tobytes() if LEAD else None
    for i in range(n):
        t = i / FPS
        if LEAD and t < LEAD:
            ff.stdin.write(cover_bytes); continue
        while ci < len(cues) - 1 and cues[ci]["end"] <= t:
            ci += 1
        mouth = cues[ci]["value"] if cues[ci]["start"] <= t < cues[ci]["end"] else "X"
        look = looks.get(i, look)
        glow = round(min(1.0, 0.35 + rms[i] * 0.9) * 5) / 5
        lid = blink.get(i, 0.0)
        fr = base.copy()
        bob = int(round(math.sin(t * 1.6) * 10))
        spec, fonte = None, None
        for (a0, b0, _), sp, fo in zip(tempi, scene_spec, fonti):
            if a0 <= t < b0:
                spec, fonte = sp, fo; ta, tb = a0, b0
        lay = lantern_layer(mood, mouth, lid, look, glow)
        if spec:
            # scena in alto (foto o animazione), Lanterna piccola sotto
            card = scene.render(spec, t - ta, tb - ta, ROOT)
            k = min(1.0, (t - ta) / 0.25)           # dissolvenza in ingresso
            if k < 1.0:
                card = card.copy(); card.putalpha(card.getchannel("A").point(lambda v: int(v * k)))
            fr.alpha_composite(card, ((W - scene.CW) // 2, 250))
            fr.alpha_composite(small(lay, mood, mouth, lid, look, glow), (0, 833 + bob // 2))
        else:
            fr.alpha_composite(lay, (0, bob - 20))
        d = ImageDraw.Draw(fr)
        if spec and fonte:
            d.text(((W - d.textlength(fonte, font=ffonte)) / 2, 1712), fonte, font=ffonte, fill=(183, 156, 255, 170))
        for a, b, txt in subs:
            if a <= t < b:
                righe = wrap(d, txt, fsub, 900)
                y = 1570 if spec else 1500
                for r in righe:
                    tw = d.textlength(r, font=fsub)
                    d.text(((W - tw) / 2, y), r, font=fsub, fill="#FFFFFF",
                           stroke_width=6, stroke_fill=BG)
                    y += 74
                break
        ff.stdin.write(fr.convert("RGB").tobytes())
    ff.stdin.close(); ff.wait()
    copertina(cfg, out_path.replace(".mp4", "-copertina.jpg"))
    print(f"ok {dur:.1f}s, {len(_cache)} pose disegnate")


if __name__ == "__main__":
    if len(sys.argv) > 3 and sys.argv[3] == "--solo-copertina":
        copertina(json.load(open(sys.argv[1])), sys.argv[2])
    else:
        main(sys.argv[1], sys.argv[2])
