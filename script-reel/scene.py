"""Scene per il Reel: foto d'epoca (bianco e nero, zoom lento) e animazioni a linee molto stilizzate.

Ogni scena e' una carta CW x CH. Si disegna al doppio della risoluzione e si riduce (linee morbide).
"""
import math, os
from PIL import Image, ImageDraw, ImageOps

CW, CH = 920, 720
S = 2
LINE = (183, 156, 255, 255)
DIM = (183, 156, 255, 110)
BG = (23, 20, 31, 255)
SW = 7 * S


def _canvas():
    im = Image.new("RGBA", (CW * S, CH * S), BG)
    return im, ImageDraw.Draw(im)


def _finish(im):
    out = im.resize((CW, CH), Image.LANCZOS)
    d = ImageDraw.Draw(out)
    d.rounded_rectangle((2, 2, CW - 3, CH - 3), radius=22, outline=LINE, width=4)
    return out


def _round_mask():
    m = Image.new("L", (CW, CH), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, CW - 1, CH - 1), radius=24, fill=255)
    return m


def _moon(d, x, y, r):
    d.ellipse((x - r, y - r, x + r, y + r), outline=LINE, width=SW)
    d.ellipse((x - r * .35, y - r * .5, x - r * .05, y - r * .2), outline=DIM, width=SW // 2)


def _stars(d, t):
    for i, (x, y) in enumerate([(120, 90), (300, 150), (520, 70), (700, 130), (840, 60), (200, 230)]):
        a = 90 + int(110 * (0.5 + 0.5 * math.sin(t * 2.2 + i * 1.7)))
        d.line((x * S - 8 * S, y * S, x * S + 8 * S, y * S), fill=(183, 156, 255, a), width=SW // 2)
        d.line((x * S, y * S - 8 * S, x * S, y * S + 8 * S), fill=(183, 156, 255, a), width=SW // 2)


def _figure(d, x, y, phase, carry_y=None, hat=True, scale=1.0, dirx=1):
    """Omino stilizzato che cammina; (x, y) = punto dei piedi a terra."""
    s = scale * S
    hip = (x, y - 90 * s)
    neck = (x, y - 150 * s)
    for sign in (1, -1):
        ang = math.sin(phase) * 0.55 * sign
        foot = (x + math.sin(ang) * 70 * s, y - 90 * s + math.cos(ang) * 90 * s * 0.98 - 0)
        d.line((*hip, *foot), fill=LINE, width=SW, joint="curve")
    d.line((*hip, *neck), fill=LINE, width=SW)
    r = 17 * s
    d.ellipse((x - r, neck[1] - 2 * r, x + r, neck[1]), outline=LINE, width=SW)
    if hat:
        d.line((x - r * 1.25, neck[1] - 2 * r, x + r * 1.25, neck[1] - 2 * r), fill=LINE, width=SW)
        d.line((x - r * .7, neck[1] - 2 * r, x - r * .5, neck[1] - 2.9 * r), fill=LINE, width=SW)
        d.line((x + r * .7, neck[1] - 2 * r, x + r * .5, neck[1] - 2.9 * r), fill=LINE, width=SW)
    if carry_y is not None:
        d.line((x, neck[1] + 20 * s, x + dirx * 48 * s, carry_y), fill=LINE, width=SW)


def tomba(t, dur):
    im, d = _canvas()
    _stars(d, t)
    _moon(d, 760 * S, 150 * S, 55 * S)
    gy = 520 * S
    d.line((0, gy, CW * S, gy), fill=LINE, width=SW)
    # lapide
    x0, x1, top = 250 * S, 450 * S, 250 * S
    d.line((x0, gy, x0, top + 70 * S), fill=LINE, width=SW)
    d.line((x1, gy, x1, top + 70 * S), fill=LINE, width=SW)
    d.arc((x0, top, x1, top + 140 * S), 180, 360, fill=LINE, width=SW)
    d.line((350 * S, top + 55 * S, 350 * S, top + 155 * S), fill=DIM, width=SW)
    d.line((315 * S, top + 85 * S, 385 * S, top + 85 * S), fill=DIM, width=SW)
    # fossa aperta, vuota: si "apre" nel tempo
    k = min(1.0, t / max(0.8, dur * 0.35))
    w = int(240 * S * k)
    cx = 640 * S
    d.rectangle((cx - w // 2, gy, cx + w // 2, gy + 150 * S), outline=LINE, width=SW)
    # mucchio di terra
    for i in range(5):
        d.arc((cx + 130 * S + i * 18 * S, gy - 30 * S, cx + 230 * S + i * 18 * S, gy + 30 * S), 180, 360, fill=DIM, width=SW // 2)
    # nebbia
    for i in range(3):
        xx = ((t * 40 + i * 330) % (CW + 300)) - 150
        yy = 440 + i * 30
        d.arc((xx * S - 120 * S, yy * S, xx * S + 120 * S, yy * S + 50 * S), 200, 340, fill=DIM, width=SW // 2)
    return _finish(im)


def ladri(t, dur):
    im, d = _canvas()
    _stars(d, t)
    _moon(d, 150 * S, 140 * S, 55 * S)
    gy = 600 * S
    d.line((0, gy, CW * S, gy), fill=LINE, width=SW)
    p = min(1.0, t / max(0.5, dur))
    x = -260 + (CW + 520) * p
    ph = t * 6.0
    K = 1.55
    cy = gy - 150 * K * S + math.sin(ph * 2) * 4 * S
    bx0, bx1 = (x - 105) * S, (x + 105) * S
    pts = [(bx0 + 26 * S, cy - 30 * S), (bx1 - 26 * S, cy - 30 * S), (bx1, cy + 8 * S),
           (bx1 - 26 * S, cy + 46 * S), (bx0 + 26 * S, cy + 46 * S), (bx0, cy + 8 * S)]
    _figure(d, (x - 165) * S, gy, ph, carry_y=cy + 8 * S, scale=K, dirx=1)
    _figure(d, (x + 165) * S, gy, ph + math.pi, carry_y=cy + 8 * S, scale=K, dirx=-1)
    d.polygon(pts, fill=BG, outline=LINE, width=SW)
    d.line((bx0 + 50 * S, cy + 8 * S, bx1 - 50 * S, cy + 8 * S), fill=DIM, width=SW // 2)
    return _finish(im)


def campo(t, dur):
    im, d = _canvas()
    gy = 400 * S
    d.line((0, gy, CW * S, gy), fill=LINE, width=SW)
    _moon(d, 770 * S, 130 * S, 50 * S)
    # spighe che ondeggiano
    for i in range(24):
        x = (30 + i * 38) * S
        h = (90 + (i * 37) % 60) * S
        sway = math.sin(t * 2.0 + i * 0.6) * 14 * S
        tip = (x + sway, gy - h)
        d.line((x, gy, *tip), fill=LINE, width=SW // 2 + 2)
        for j in range(3):
            fy = gy - h * (0.55 + j * 0.15)
            fx = x + sway * (0.55 + j * 0.15)
            d.line((fx, fy, fx - 12 * S, fy - 14 * S), fill=LINE, width=SW // 2)
            d.line((fx, fy, fx + 12 * S, fy - 14 * S), fill=LINE, width=SW // 2)
    # bara sotto terra: compare a meta' scena, tratteggiata
    a = max(0.0, min(1.0, (t - dur * 0.35) / 0.6))
    col = (183, 156, 255, int(230 * a))
    cx, cy = 460 * S, 560 * S
    pts = [(cx - 190 * S, cy - 30 * S), (cx + 190 * S, cy - 30 * S), (cx + 230 * S, cy + 20 * S),
           (cx + 190 * S, cy + 70 * S), (cx - 190 * S, cy + 70 * S), (cx - 230 * S, cy + 20 * S)]
    for i in range(len(pts)):
        p0, p1 = pts[i], pts[(i + 1) % len(pts)]
        n = 8
        for k in range(n):
            if k % 2 == 0:
                d.line((p0[0] + (p1[0] - p0[0]) * k / n, p0[1] + (p1[1] - p0[1]) * k / n,
                        p0[0] + (p1[0] - p0[0]) * (k + 1) / n, p0[1] + (p1[1] - p0[1]) * (k + 1) / n), fill=col, width=SW)
    return _finish(im)


def cabina(t, dur):
    im, d = _canvas()
    _stars(d, t)
    gy = 600 * S
    d.line((0, gy, CW * S, gy), fill=LINE, width=SW)
    for n, cx in enumerate([180, 460, 740]):
        x0, x1, top = (cx - 70) * S, (cx + 70) * S, 230 * S
        d.rectangle((x0, top, x1, gy), outline=LINE, width=SW)
        d.line((x0, top + 60 * S, x1, top + 60 * S), fill=DIM, width=SW // 2)
        d.line((cx * S, top, cx * S, gy), fill=DIM, width=SW // 2)
        on = 0.5 + 0.5 * math.sin(t * 3 + n * 2.1)
        r = 22 * S
        d.ellipse((cx * S - r, top - 60 * S - r, cx * S + r, top - 60 * S + r),
                  outline=LINE, width=SW, fill=(183, 156, 255, int(40 + 140 * on)))
    return _finish(im)



def _ship(d, x, gy, k, tilt=0.0, funnels=3):
    """Scafo e fumaioli stilizzati; tilt = inclinazione in radianti attorno alla poppa."""
    def P(px, py):
        px, py = px * k, py * k
        c, sn = math.cos(tilt), math.sin(tilt)
        return ((x + px * c + py * sn) * S, (gy + (-px * sn + py * c)) * S)
    hull = [(-200, -50), (200, -50), (240, -80), (190, 0), (-170, 0)]
    d.polygon([P(*p) for p in hull], outline=LINE, fill=BG, width=SW)
    d.line([P(-170, -50), P(-170, -90), P(150, -90), P(200, -50)], fill=LINE, width=SW, joint="curve")
    for i in range(funnels):
        fx = -90 + i * 70
        d.polygon([P(fx - 18, -90), P(fx + 18, -90), P(fx + 14, -160), P(fx - 14, -160)], outline=LINE, width=SW)


def nave(t, dur):
    """Una grande nave che scivola sull'acqua, poi un incrociatore piu' piccolo che le incrocia la rotta."""
    im, d = _canvas()
    _stars(d, t)
    gy = 560
    for i in range(3):
        yy = (gy + 20 + i * 36) * S
        for j in range(8):
            xx = ((j * 130 + t * (30 + i * 12) * (1 if i % 2 else -1)) % (CW + 160)) - 80
            d.arc((xx * S, yy, (xx + 100) * S, yy + 24 * S), 200, 340, fill=DIM, width=SW // 2)
    p = min(1.0, t / max(0.5, dur))
    _ship(d, 140 + 380 * p, gy, 1.5)
    x2 = CW + 200 - 330 * p
    _ship(d, x2, gy + 14, 0.8, funnels=2)
    return _finish(im)


def scialuppa(t, dur):
    im, d = _canvas()
    _stars(d, t)
    _moon(d, 770 * S, 130 * S, 50 * S)
    gy = 470
    for i in range(4):
        yy = (gy + 70 + i * 40) * S
        for j in range(9):
            xx = ((j * 120 + t * 25 * (1 if i % 2 else -1)) % (CW + 160)) - 80
            d.arc((xx * S, yy, (xx + 100) * S, yy + 24 * S), 200, 340, fill=DIM, width=SW // 2)
    bob = math.sin(t * 2.2) * 8
    cx, cy = 460, gy + 40 + bob
    d.polygon([(cx * S - 220 * S, cy * S - 20 * S), (cx * S + 220 * S, cy * S - 20 * S),
               (cx * S + 150 * S, cy * S + 55 * S), (cx * S - 150 * S, cy * S + 55 * S)], outline=LINE, fill=BG, width=SW)
    for i, hx in enumerate([-120, -50, 20, 90, 150]):  # sagome sedute
        d.ellipse((cx * S + hx * S - 20 * S, cy * S - 80 * S, cx * S + hx * S + 20 * S, cy * S - 40 * S), outline=LINE, width=SW // 2 + 2)
        d.line((cx * S + hx * S, cy * S - 40 * S, cx * S + hx * S, cy * S - 20 * S), fill=LINE, width=SW // 2 + 2)
    # piccolo fagotto in braccio (fiamma viola)
    a = 0.5 + 0.5 * math.sin(t * 3)
    d.ellipse((cx * S - 50 * S, cy * S - 55 * S, cx * S - 20 * S, cy * S - 35 * S), outline=(183, 156, 255, int(120 + 135 * a)), width=SW // 2)
    return _finish(im)


def eliche(t, dur):
    """Mina, nave che si inclina, e un'elica che gira."""
    im, d = _canvas()
    gy = 480
    d.line((0, gy * S, CW * S, gy * S), fill=LINE, width=SW)
    k = min(1.0, t / max(1.0, dur * 0.7))
    _ship(d, 420, gy - 20 + 120 * k, 1.5, tilt=0.35 * k)
    # elica
    ex, ey = 780, 640
    for i in range(3):
        ang = t * 7 + i * 2.094
        d.line((ex * S, ey * S, (ex + 90 * math.cos(ang)) * S, (ey + 90 * math.sin(ang)) * S), fill=LINE, width=SW)
    d.ellipse((ex * S - 12 * S, ey * S - 12 * S, ex * S + 12 * S, ey * S + 12 * S), outline=LINE, width=SW // 2)
    # mina: sfera con punte, galleggia
    mx, my = 120, 560 + math.sin(t * 2) * 10
    d.ellipse((mx * S - 36 * S, my * S - 36 * S, mx * S + 36 * S, my * S + 36 * S), outline=DIM, width=SW)
    for i in range(8):
        a2 = i * math.pi / 4
        d.line(((mx + 36 * math.cos(a2)) * S, (my + 36 * math.sin(a2)) * S, (mx + 54 * math.cos(a2)) * S, (my + 54 * math.sin(a2)) * S), fill=DIM, width=SW // 2)
    return _finish(im)

ANIM = {"nave": nave, "scialuppa": scialuppa, "eliche": eliche, "tomba": tomba, "ladri": ladri, "campo": campo, "cabina": cabina}
_foto_cache = {}


def foto(path, t, dur):
    if path not in _foto_cache:
        im = ImageOps.grayscale(Image.open(path)).convert("RGB")
        w, h = im.size
        sc = max(CW * 1.12 / w, CH * 1.12 / h)
        _foto_cache[path] = im.resize((int(w * sc), int(h * sc)), Image.LANCZOS)
    im = _foto_cache[path]
    k = 1.0 + 0.06 * min(1.0, t / max(1.0, dur))
    w, h = im.size
    cw, ch = CW / k * 1.0, CH / k * 1.0
    left, top = (w - cw) / 2, max(0, (h - ch) * 0.28)
    c = im.crop((int(left), int(top), int(left + cw), int(top + ch))).resize((CW, CH), Image.LANCZOS).convert("RGBA")
    # velo viola leggero: coerenza con la pagina
    veil = Image.new("RGBA", (CW, CH), (60, 40, 110, 55))
    c = Image.alpha_composite(c, veil)
    out = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    out.paste(c, (0, 0), _round_mask())
    ImageDraw.Draw(out).rounded_rectangle((2, 2, CW - 3, CH - 3), radius=22, outline=LINE, width=4)
    return out


def render(spec, t, dur, root):
    """spec: 'foto:nome.jpg' oppure 'anim:nome'."""
    kind, name = spec.split(":", 1)
    if kind == "anim":
        return ANIM[name](t, dur)
    return foto(os.path.join(root, "foto", name), t, dur)


# ---- nuove animazioni (18/12) ----
from PIL import ImageFont
_F = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"


def _L(d, pts, col=LINE, w=SW):
    d.line([(x * S, y * S) for x, y in pts], fill=col, width=w, joint="curve")


def _E(d, cx, cy, rx, ry=None, col=LINE, w=SW, fill=None):
    ry = rx if ry is None else ry
    d.ellipse(((cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S), outline=col, width=w, fill=fill)


def _R(d, x0, y0, x1, y1, col=LINE, w=SW, fill=None):
    d.rectangle((x0 * S, y0 * S, x1 * S, y1 * S), outline=col, width=w, fill=fill)


def _A(col, a):
    return (col[0], col[1], col[2], int(a))


def _ground(d, y):
    _L(d, [(0, y), (CW, y)])


def _snow(d, t, n=40):
    for i in range(n):
        x = (i * 97 + 13 * math.sin(t + i)) % CW
        y = (i * 53 + t * (40 + (i % 5) * 12)) % CH
        _E(d, x, y, 3, col=DIM, w=S * 2)


def _text(im, xy, s, size, col=LINE, anchor="mm"):
    ImageDraw.Draw(im).text((xy[0] * S, xy[1] * S), s, font=ImageFont.truetype(_F, size * S), fill=col, anchor=anchor)


def libro(t, dur):
    im, d = _canvas(); _stars(d, t)
    cx, cy = 460, 420
    for sg in (-1, 1):
        _L(d, [(cx, cy - 150), (cx + sg * 300, cy - 190), (cx + sg * 300, cy + 130), (cx, cy + 170), (cx, cy - 150)])
    for i in range(5):  # righe di testo che svaniscono una a una
        a = max(0.0, min(1.0, 1.0 - (t - i * dur / 7) / 1.0))
        for sg in (-1, 1):
            y = cy - 100 + i * 45
            _L(d, [(cx + sg * 40, y - 10 * sg * 0.0), (cx + sg * 250, y - 25)], col=_A(LINE, 40 + 190 * a), w=SW // 2)
    px = 640 + 30 * math.sin(t * 2); py = 220 + 15 * math.sin(t * 3)
    _L(d, [(px, py), (px - 70, py + 120)], w=SW + 4); _L(d, [(px - 70, py + 120), (px - 78, py + 138)], col=DIM)
    return _finish(im)


def auto(t, dur):
    im, d = _canvas(); _stars(d, t); _moon(d, 780, 120, 48)
    _ground(d, 560)
    p = min(1.0, t / max(0.5, dur)); x = -200 + 900 * p + math.sin(t * 9) * 2
    for k in range(4):  # alberi che scorrono
        tx = (700 - (t * 160 + k * 260)) % (CW + 200) - 100
        _L(d, [(tx, 560), (tx, 470)]); _E(d, tx, 450, 34, col=DIM)
    _R(d, x, 470, x + 200, 540); _L(d, [(x + 40, 470), (x + 70, 425), (x + 150, 425), (x + 175, 470)])
    for wx in (x + 45, x + 155):
        _E(d, wx, 548, 24, fill=BG); _E(d, wx, 548, 6, w=S * 3)
    cone = [(x + 200, 500), (x + 420, 450), (x + 420, 560)]
    d.polygon([(a * S, b * S) for a, b in cone], fill=(183, 156, 255, 45))
    return _finish(im)


def cava(t, dur):
    im, d = _canvas(); _stars(d, t)
    _L(d, [(0, 380), (520, 380), (560, 470), (600, 700)]); _L(d, [(560, 470), (920, 520)], col=DIM)
    for k in range(5): _L(d, [(580 + k * 60, 520 + k * 12), (610 + k * 60, 560 + k * 14)], col=DIM)
    for i, bx in enumerate((60, 200, 330)):
        _E(d, bx, 345, 30, col=DIM); _L(d, [(bx, 375), (bx, 380)], col=DIM)
    x = 330; tilt = 0.14
    _R(d, x, 280, x + 200, 350, fill=BG); _L(d, [(x + 40, 280), (x + 70, 235), (x + 150, 235), (x + 175, 280)])
    for wx in (x + 45, x + 155): _E(d, wx, 358, 24, fill=BG)
    a = 0.5 + 0.5 * math.sin(t * 3)
    _R(d, x + 20, 300, x + 75, 330, col=_A(LINE, 120 + 130 * a)); _L(d, [(x + 100, 300), (x + 150, 300)], col=DIM)  # valigia
    _L(d, [(x + 150, 330), (x + 185, 300)], col=_A(LINE, 120 + 130 * a))  # pelliccia
    return _finish(im)


def ricerca(t, dur):
    im, d = _canvas(); _stars(d, t); _ground(d, 600)
    for i in range(7):
        x = (i * 150 + t * 45) % (CW + 160) - 80; ph = t * 5 + i
        y = 600 + (i % 3) * 8
        _figure(d, x * S, y * S, ph, carry_y=(y - 110) * S, hat=False, scale=0.8, dirx=1)
        lx, ly = x + 38, y - 105
        _E(d, lx, ly, 11, fill=(183, 156, 255, int(110 + 120 * (0.5 + 0.5 * math.sin(t * 4 + i)))))
        d.polygon([((lx - 40) * S, (ly - 50) * S), ((lx + 40) * S, (ly - 50) * S), (lx * S, ly * S)], fill=(183, 156, 255, 22))
    return _finish(im)


def albergo(t, dur):
    im, d = _canvas(); _stars(d, t); _ground(d, 640)
    _R(d, 160, 200, 760, 640); _L(d, [(130, 200), (460, 120), (790, 200)])
    lit = int(t * 1.5) % 8
    for r in range(3):
        for c in range(5):
            x0, y0 = 210 + c * 105, 250 + r * 110; k = r * 5 + c
            _R(d, x0, y0, x0 + 60, y0 + 70, fill=(183, 156, 255, 130) if k == (lit * 2 + 1) % 15 else None)
    _R(d, 420, 560, 500, 640, fill=BG)
    _L(d, [(100, 160), (100, 100)], col=DIM); _R(d, 100, 100, 160, 120, col=DIM)
    return _finish(im)


def memoria(t, dur):
    im, d = _canvas()
    _L(d, [(330, 640), (340, 480), (300, 420), (330, 380), (320, 300), (380, 200), (480, 170), (580, 210), (620, 300), (600, 380), (570, 440), (580, 640)])
    for i in range(46):
        a0 = i * 2.39996; r = 20 + (i * 11) % 120
        x, y = 470 + r * math.cos(a0) * 0.9, 300 + r * math.sin(a0) * 0.9
        fade = max(0.0, min(1.0, (t * 0.7 - i / 46.0) * 2))
        y -= 120 * fade; x += 40 * fade * math.sin(i)
        _E(d, x, y, 6, col=_A(LINE, 230 * (1 - fade)), w=S * 3)
    return _finish(im)


def chiesa(t, dur):
    im, d = _canvas(); _stars(d, t); _snow(d, t); _ground(d, 600)
    _R(d, 330, 340, 590, 600); _L(d, [(310, 340), (460, 250), (610, 340)])
    _R(d, 590, 180, 680, 600); _L(d, [(580, 180), (635, 90), (690, 180)]); _L(d, [(635, 90), (635, 50)]); _L(d, [(615, 70), (655, 70)])
    sw = math.sin(t * 3) * 10
    _E(d, 635 + sw, 240, 16, col=DIM)
    _R(d, 420, 440, 500, 600, fill=(183, 156, 255, 60)); _E(d, 460, 340 + 20, 0.1)
    for x0 in (355, 535): _R(d, x0, 390, x0 + 30, 450, fill=(183, 156, 255, 100))
    return _finish(im)


def penna(t, dur):
    im, d = _canvas(); _stars(d, t)
    _R(d, 230, 150, 690, 620, fill=BG)
    n = int(min(1.0, t / max(1.0, dur * 0.6)) * 9)
    for i in range(9):
        y = 210 + i * 42; L = 380 if i % 3 != 2 else 220
        a = 230 if i < n else 40
        _L(d, [(270, y), (270 + L * min(1.0, (t * 0.6 - i * 0.18)), y)] if i < n else [(270, y), (270 + L, y)], col=_A(LINE, a), w=SW // 2)
    py = 130 + 40 * math.sin(t * 2); _L(d, [(600, py), (540, py + 140)], w=SW + 4)
    return _finish(im)


def chiesa_note(t, dur):
    im, d = _canvas(); _stars(d, t); _snow(d, t, 24); _ground(d, 620)
    _R(d, 160, 330, 480, 620); _L(d, [(140, 330), (320, 240), (500, 330)])
    _R(d, 270, 470, 350, 620, fill=(183, 156, 255, 60))
    cx, cy = 690, 520  # chitarra
    _E(d, cx, cy + 40, 70, 85); _E(d, cx, cy - 55, 48, 55); _E(d, cx, cy, 20, col=DIM)
    _L(d, [(cx, cy - 100), (cx, cy - 260)], w=SW + 2)
    for i in range(6):
        p = (t * 0.45 + i / 6.0) % 1.0; x = cx - 120 - p * 260; y = cy - 140 - p * 220 + math.sin(p * 9 + i) * 18
        a = 255 * (1 - p)
        _E(d, x, y, 12, col=_A(LINE, a), w=S * 4); _L(d, [(x + 12, y), (x + 12, y - 45)], col=_A(LINE, a), w=S * 4)
    return _finish(im)


def onde(t, dur):
    im, d = _canvas(); _stars(d, t * 0.5)
    pts = [(270, 380), (430, 300), (560, 420), (690, 340), (780, 470), (350, 520)]
    for k, (x, y) in enumerate(pts):
        for j in range(3):
            p = (t * 0.5 + j / 3.0 - k * 0.12) % 1.0
            if t * 0.5 - k * 0.12 < -0.01: continue
            _E(d, x, y, 12 + p * 110, col=_A(LINE, 200 * (1 - p)), w=S * 3)
        _E(d, x, y, 8, fill=LINE)
    return _finish(im)


def lettera(t, dur):
    im, d = _canvas(); _stars(d, t)
    p = min(1.0, t / max(1.0, dur * 0.8)); x = 120 + 520 * p; y = 380 - 80 * math.sin(p * math.pi)
    _R(d, x, y, x + 220, y + 150, fill=BG); _L(d, [(x, y), (x + 110, y + 85), (x + 220, y)])
    for k in range(3): _L(d, [(x - 40 - k * 40, y + 40 + k * 30), (x - 8, y + 40 + k * 30)], col=DIM)
    _ground(d, 640); _R(d, 760, 450, 860, 640, col=DIM); _L(d, [(745, 450), (810, 400), (875, 450)], col=DIM)
    return _finish(im)


def monete(t, dur):
    im, d = _canvas(); _ground(d, 620)
    _R(d, 150, 300, 300, 420, fill=BG); _L(d, [(150, 300), (225, 260), (300, 300)])
    for i in range(5):
        p = (t * 0.55 + i / 5.0) % 1.0; x = 300 + p * 330; y = 360 - 110 * math.sin(p * math.pi) + 170 * p * p
        _E(d, x, y, 17, fill=_A(LINE, 60)); _L(d, [(x - 6, y), (x + 6, y)], w=S * 3)
    for k in range(2):
        _figure(d, (690 + k * 110) * S, 620 * S, 0.0, hat=False, scale=1.4)
    return _finish(im)


def cappella(t, dur):
    im, d = _canvas(); _stars(d, t); _snow(d, t, 30); _ground(d, 610)
    _R(d, 330, 400, 590, 610); _L(d, [(310, 400), (460, 300), (610, 400)]); _L(d, [(460, 300), (460, 240)]); _L(d, [(435, 265), (485, 265)])
    a = 0.5 + 0.5 * math.sin(t * 3)
    _R(d, 425, 470, 495, 610, fill=(183, 156, 255, int(60 + 120 * a)))
    for r in (110, 160, 210):
        _E(d, 460, 520, r, col=_A(LINE, 50 * (1 - r / 260)), w=S * 3)
    return _finish(im)


def trincee(t, dur):
    im, d = _canvas(); _stars(d, t)
    for x0, sg in ((60, 1), (860, -1)):
        _L(d, [(x0 - sg * 40, 470), (x0, 470), (x0, 640)])
        for k in range(5): _L(d, [(x0 - sg * 40 + sg * k * 60, 470), (x0 - sg * 40 + sg * k * 60, 450)], col=DIM, w=S * 3)
    _ground(d, 640)
    p = 0.5 + 0.5 * math.sin(t * 1.5)
    _L(d, [(200, 560), (720, 560)], col=DIM, w=S * 3)
    for x in (200, 720): _L(d, [(x, 545), (x, 575)], col=DIM, w=S * 3)
    for i in range(9):
        x = 180 + i * 70 + math.sin(t + i) * 4; _E(d, x, 300 + (i % 3) * 30, 3, col=DIM, w=S * 2)
    return _finish(im)


def vigilia(t, dur):
    im, d = _canvas(); _stars(d, t); _moon(d, 770, 110, 46); _ground(d, 600)
    for k in range(4):
        x = 150 + k * 190; a = 0.5 + 0.5 * math.sin(t * 3 + k)
        _L(d, [(x, 600), (x, 470)]); 
        for j in range(3):
            w = 70 - j * 18; yy = 470 - j * 55
            _L(d, [(x - w, yy + 35), (x, yy - 30), (x + w, yy + 35)])
        _E(d, x + 28, 495, 8, fill=(183, 156, 255, int(80 + 170 * a)))  # lanterna
    for i in range(5):
        p = (t * 0.4 + i / 5.0) % 1.0; x = 110 + p * 700; y = 220 - 70 * p + math.sin(p * 8 + i) * 16
        _E(d, x, y, 10, col=_A(LINE, 255 * (1 - p)), w=S * 4); _L(d, [(x + 10, y), (x + 10, y - 38)], col=_A(LINE, 255 * (1 - p)), w=S * 4)
    return _finish(im)


def incontro(t, dur, rev=False):
    im, d = _canvas(); _stars(d, t); _ground(d, 620)
    p = min(1.0, t / max(1.0, dur * 0.7)); p = 1 - p if rev else p
    x1 = 120 + 290 * p; x2 = 800 - 290 * p; ph = t * 5 * (-1 if rev else 1)
    _figure(d, x1 * S, 620 * S, ph, carry_y=(620 - 120) * S, hat=True, scale=1.9, dirx=1)
    _figure(d, x2 * S, 620 * S, ph + 3, carry_y=(620 - 120) * S, hat=True, scale=1.9, dirx=-1)
    if p > 0.92 and not rev:
        for i in range(6):
            a = i * math.pi / 3 + t; _L(d, [(460 + 30 * math.cos(a), 400 + 30 * math.sin(a)), (460 + 55 * math.cos(a), 400 + 55 * math.sin(a))], col=DIM)
    return _finish(im)


def separati(t, dur):
    return incontro(t, dur, rev=True)


def pallone(t, dur):
    im, d = _canvas(); _ground(d, 620)
    _figure(d, 220 * S, 620 * S, 0.0, hat=True, scale=1.9); _figure(d, 700 * S, 620 * S, 0.0, hat=True, scale=1.9, dirx=-1)
    p = (t * 0.55) % 1.0; q = p * 2 if p < .5 else 2 - p * 2
    x = 250 + 420 * q; y = 560 - 190 * abs(math.sin(p * math.pi * 2))
    _E(d, x, y, 30, fill=BG); _L(d, [(x - 30, y), (x + 30, y)], col=DIM, w=S * 3); _L(d, [(x, y - 30), (x, y + 30)], col=DIM, w=S * 3)
    _E(d, x, 620, 28, 7, col=DIM, w=S * 3)
    return _finish(im)


def spari(t, dur):
    im, d = _canvas(); _stars(d, t)
    for x0, sg in ((70, 1), (850, -1)):
        _L(d, [(x0 - sg * 50, 470), (x0, 470), (x0, 640)])
    _ground(d, 640)
    for i in range(6):
        p = (t * 1.4 + i / 6.0) % 1.0; sg = 1 if i % 2 == 0 else -1
        x = (120 + 680 * p) if sg == 1 else (800 - 680 * p); y = 420 - 20 * i % 60
        _L(d, [(x, y), (x + sg * 40, y)], w=SW + 2)
    for x0 in (130, 790):
        a = 0.5 + 0.5 * math.sin(t * 13)
        for k in range(5): _L(d, [(x0, 440), (x0 + (k - 2) * 24, 400)], col=_A(LINE, 255 * a), w=S * 4)
    return _finish(im)


def calendario(t, dur):
    im, d = _canvas()
    _R(d, 250, 130, 670, 600, fill=BG); _R(d, 250, 130, 670, 230, fill=(183, 156, 255, 70))
    for x in (340, 580): _L(d, [(x, 100), (x, 160)], w=SW + 2)
    y0 = 1914 + min(4, int(t / max(0.8, dur * 0.2)))
    _text(im, (460, 410), str(y0), 150, col=LINE)
    return _finish(im)


ANIM.update({"libro": libro, "auto": auto, "cava": cava, "ricerca": ricerca, "albergo": albergo, "memoria": memoria,
             "chiesa": chiesa, "penna": penna, "chiesa_note": chiesa_note, "onde": onde, "lettera": lettera, "monete": monete,
             "cappella": cappella, "trincee": trincee, "vigilia": vigilia, "incontro": incontro, "separati": separati,
             "pallone": pallone, "spari": spari, "calendario": calendario})
